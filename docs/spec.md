# Spec

## Problem
This is an application for me to use to monitor the Uptime and Status of my applications.
This application will solve the following major issues for me
- Tracking downtimes
- Noticing trends in downtimes
- Alerts me when downtimes happen

Currently, I wait for users to notice.. or for me to notice. This is an issue because it means 
there can be a significant downtime because sometimes users may not even notify.

## What it does
<!-- 3-6 bullets, each something a user can do or see. -->
- Shows users current status of an app
- Shows users historical status of an app
- Shows users trends in downtimes of an app.. meaning something like it is down every Monday for example. There will be visualization of the spikes in downtime or something. The trends will be visual -- but noticed by humans.
- Users can add sites (healthcheck urls for apps) with the needed config. URL, Thresholds etc.
- Users can configure schedule for polls.
- Configure notications to users for downtimes.

## What it does not do
<!-- At least 3 things you're deliberately leaving out of v1. -->
- Handle fixing downed apps
- Show causes of downed apps
- Allow all users to log in and see status

## Rules
<!-- What counts as "down"? One failed check or several? Which status codes?
     How long before a timeout? When does an alert send, and when does it not? -->

### Checks

- A check is one `GET` request to the site's URL. It succeeds on a 2xx response received in full within 10 seconds. Anything else fails, including redirects, which are not followed.
- A check that never ran is not a failure. It leaves a gap in history and changes no status or counter. Missed checks are not made up later.
- A success sets the consecutive failure count to 0. A failure adds 1.
- Discard a result if the site was removed, its URL changed or its account was deleted while the check ran.
- A 2xx response only proves that the health check URL answered, not that the whole application works.

### Site statuses

- `UNKNOWN` — The site has no completed checks since it was added or last reset.
- `HEALTHY` — Checks are passing and the site is outside the recovery window.
- `FAILING` — The site reached the consecutive failure threshold or failed again during recovery.
- `RECOVERING` — Checks are passing again after `FAILING`, but the site has yet to complete 15 minutes of uninterrupted success.
- `DEGRADED` — One or more checks have failed in a row, but the site has yet to reach the configured failure threshold for a new outage.

### State transitions

| Current State | Event | Guard | Next State | Action |
| ------------- | ----- | ----- | ---------- | ------ |
| UNKNOWN       | Success | Always | HEALTHY    | —      |
| UNKNOWN       | Failure | Consecutive failures including this check < configured failure threshold | DEGRADED | — |
| UNKNOWN       | Failure | Consecutive failures including this check ≥ configured failure threshold | FAILING | Open an incident and send one outage alert |
| HEALTHY       | Success | Always | HEALTHY    | —      |
| HEALTHY       | Failure | Consecutive failures including this check < configured failure threshold | DEGRADED | — |
| HEALTHY       | Failure | Consecutive failures including this check ≥ configured failure threshold | FAILING | Open an incident and send one outage alert |
| DEGRADED      | Success | Always | HEALTHY    | — |
| DEGRADED      | Failure | Consecutive failures including this check < configured failure threshold | DEGRADED | — |
| DEGRADED      | Failure | Consecutive failures including this check ≥ configured failure threshold | FAILING | Open an incident and send one outage alert |
| FAILING       | Success | Always | RECOVERING | Start the recovery timer |
| FAILING       | Failure | Always | FAILING | — |
| RECOVERING    | Success | < 15 minutes since recovery began | RECOVERING | — |
| RECOVERING    | Success | ≥ 15 minutes since recovery began | HEALTHY | Close the incident and send a recovery email |
| RECOVERING    | Failure | Always | FAILING | Reset the recovery timer and keep the incident open |

- Recovery begins at the `recorded_at` of the first success after `FAILING`. Gaps from missed checks do not reset it.
- A changed failure threshold applies from the next completed check.

### Resetting a site

Changing a site's URL, removing the site or deleting its account resets monitoring:

- Set `status` to `UNKNOWN`, `consecutive_fails` to 0, and clear `recovery_started_at` and `last_checked_at`.
- Close any open incident with reason `RESET` and send no recovery email.
- Cancel unsent alerts. History is kept.

### Notifications

- V1 sends notifications by email only. Send an outage email when an incident opens, or when a configuration is added while an incident is open.
- A site can have multiple notification channels. Each configuration belongs to one site.
- Each configuration gets one email per event, addressed to all its recipients. Someone listed in two configurations gets two emails.
- An incident still opens when a site has no configurations. No alerts are created until a configuration is added.
- Retry timeouts, network errors, 429 and 5xx responses from the email provider. Wait 1 minute, then double the wait up to 1 hour. Give up 24 hours after the alert was created.
- Do not retry other rejections, such as an invalid address.
- Keep the same incident open throughout recovery. A failed recovery does not trigger another outage alert.
- Escalate once when an incident has been open for six hours, even if the site is recovering. The clock starts at `opened_at`. If the incident closes at or before the six-hour mark, do not escalate.
- Escalation applies to each configuration separately. One added after the six-hour mark gets the outage email, then the escalation on the next run of the escalation job.
- "Sent" means the email provider accepted the message. Confirming delivery to the inbox is out of scope for v1.

## Data model
<!-- Tables, columns, types, and how they relate. -->
### Users

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| name | varchar | NOT NULL |
| email | varchar | NOT NULL, unique index on `lower(email)` |
| google_sub | varchar | NOT NULL UNIQUE |
| time_zone | varchar | NOT NULL DEFAULT 'UTC' |
| created_at | timestamptz | NOT NULL |
| updated_at | timestamptz | NOT NULL |
| deleted_at | timestamptz | NULL |

`google_sub` is the `sub` claim from the verified Google token. Use it to identify the user, because their email can change. We store no passwords.

`time_zone` is an IANA name such as `America/New_York`. `email` is copied from Google when the account is created and does not follow later changes.

### Sites
| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| name | varchar | NOT NULL |
| url | varchar | NOT NULL |
| user_id | bigint | NOT NULL REFERENCES users(id) |
| schedule | varchar | NOT NULL |
| consecutive_fails_threshold | int | NOT NULL |
| consecutive_fails | int | NOT NULL |
| status | site_status | NOT NULL DEFAULT 'UNKNOWN' |
| recovery_started_at | timestamptz | NULL unless `status` is `RECOVERING` |
| last_checked_at | timestamptz | NULL until a check completes |
| deleted_at | timestamptz | NULL |

- `schedule` is a crontab expression.
- `consecutive_fails_threshold` sets the number of consecutive failures required to open an incident and send an outage alert. `consecutive_fails` tracks the current count.
- `status` is the authoritative current status. A restarted worker reads it with `consecutive_fails` and `recovery_started_at`, so it needs nothing from memory.
- `deleted_at` marks a removed site. Restoring an account does not clear it.

### Account deletion and restoration

- Soft deletion sets `users.deleted_at` to the deletion time. Keep the user and site records.
- Require `users.deleted_at IS NULL` for sign-in, account access and monitoring. Skip checks and alerts for deleted accounts.
- Keep the unique email index across all accounts. A deleted user must request restoration to reuse the account.
- Restoring an account clears `users.deleted_at`. Previously monitored sites resume automatically on their schedules. Sites already removed before account deletion stay inactive.

### Notifications
| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| name | varchar | NOT NULL |
| recipients_emails | array[varchar] | NOT NULL |
| site_id | bigint | NOT NULL REFERENCES sites(id) |
| deleted_at | timestamptz | NULL |

`name` tells apart two configurations on one site. `deleted_at` marks a removed configuration, because past alerts still reference it.

### Incidents

One row exists because a site went down once.

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| site_id | bigint | NOT NULL REFERENCES sites(id) |
| opened_at | timestamptz | NOT NULL |
| closed_at | timestamptz | NULL while the incident is open |
| close_reason | incident_close_reason | NULL while the incident is open |

```sql
CREATE TYPE incident_close_reason AS ENUM ('RECOVERED', 'RESET');
```

A unique index on `site_id` where `closed_at IS NULL` allows one open incident per site.

### Alerts

One row exists because one notification configuration needs to be told about one incident event.

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| incident_id | bigint | NOT NULL REFERENCES incidents(id) |
| notification_id | bigint | NOT NULL REFERENCES notifications(id) |
| kind | alert_kind | NOT NULL |
| created_at | timestamptz | NOT NULL |
| sent_at | timestamptz | NULL until the email provider accepts the send |
| attempts | int | NOT NULL DEFAULT 0 |
| next_attempt_at | timestamptz | NOT NULL |
| stopped_at | timestamptz | NULL unless cancelled or given up |

```sql
CREATE TYPE alert_kind AS ENUM ('OUTAGE', 'ESCALATION', 'RECOVERY');
```

- `UNIQUE (incident_id, notification_id, kind)` allows one alert of each kind per configuration and incident.
- Create outage and recovery alerts in the same transaction that opens or closes the incident.
- When a configuration is added to a site with an open incident, create its outage alert in the same transaction that adds it.
- Every minute, a background job finds each pair of an open incident and one of its site's configurations where `opened_at` is more than six hours ago and the pair has no `ESCALATION` alert, and creates one. It skips removed configurations.
- If two runs of the job overlap, the unique constraint rejects the second alert. Ignore that conflict.
- After a restart, alerts with `sent_at IS NULL` and `stopped_at IS NULL` still need sending.
- Send the alert `id` to the email provider as an idempotency key. If the worker crashes after a send but before saving `sent_at`, the retry does not produce a second email. This requires a provider that supports idempotency keys for at least 24 hours.

### Site status enum

The PostgreSQL type `site_status` defines the five [site statuses](#site-statuses)
used by the state machine. See the [enum decision](decisions/001-site-status.md).

```sql
CREATE TYPE site_status AS ENUM (
    'UNKNOWN',
    'HEALTHY',
    'DEGRADED',
    'FAILING',
    'RECOVERING'
);
```

### StatusLog

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| site_id | bigint | NOT NULL REFERENCES sites(id) |
| scheduled_for | timestamptz | NOT NULL |
| recorded_at | timestamptz | NOT NULL |
| succeeded | boolean | NOT NULL |
| status | site_status | NOT NULL |
| http_status | int | NULL when no response arrived |
| response_ms | int | NULL when no full response arrived |
| failure_reason | check_failure_reason | NULL when the check succeeded |

```sql
CREATE TYPE check_failure_reason AS ENUM ('TIMEOUT', 'CONNECTION', 'HTTP_STATUS');
```

- One row exists for every completed check, not only for status changes.
- `scheduled_for` is when the check was due. `recorded_at` is when it finished. `status` is the site's status after the check.
- `PRIMARY KEY (site_id, scheduled_for)` makes a repeat of the same check a conflict, so two workers cannot count it twice.

### Recording a check

Do all of this in one transaction, so a crash leaves either every change or none:

1. Lock the site row. Discard the result if [the check rules](#checks) say so, or if a later scheduled check is already recorded.
2. Insert the `StatusLog` row. Stop if that check is already recorded.
3. Apply the state transition and update the site.
4. Open or close the incident and create its alerts, if the transition calls for it.

Emails are sent after the transaction commits.

## API
<!-- Method, path, request, response, and errors for each endpoint. -->

### Conventions

- Auth: Google OAuth. Send the Google ID token, which is a JWT, as `Authorization: Bearer <token>`. The API verifies its signature, issuer, audience and expiry, and requires `email_verified`. It checks the account on every request, so deletion takes effect immediately.
- Error body: Every error uses this shape. `fields` appears only for `VALIDATION_FAILED`.

```json
{
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "Some fields are invalid.",
    "fields": { "schedule": "Must be a valid crontab expression." }
  }
}
```

- Times: ISO 8601 strings in UTC, such as `2026-01-05T14:00:00Z`. The dashboard displays them in the user's `time_zone`.
- Unknown body fields are rejected with 422.
- When two updates compete, the last write to each field wins.

### Endpoints

| User action | Method | Path | Signed in? |
| --- | --- | --- | --- |
| Add user | POST | `/user` | Yes |
| Get user | GET | `/user` | Yes |
| Restore user | POST | `/user/restore` | Yes |
| Remove user | DELETE | `/user/<user_id>` | Yes |
| Update user | PATCH | `/user/<user_id>` | Yes |
| Get sites | GET | `/sites` | Yes |
| Add a site | POST | `/site` | Yes |
| Delete a site | DELETE | `/site/<site_id>` | Yes |
| Update a site | PATCH | `/site/<site_id>` | Yes |
| Get a site | GET | `/site/<site_id>` | Yes |
| Get site history | GET | `/site/<site_id>/history` | Yes |
| Get site incidents | GET | `/site/<site_id>/incidents` | Yes |
| Get site trends | GET | `/site/<site_id>/trends` | Yes |
| Get notifications | GET | `/site/<site_id>/notifications` | Yes |
| Add a notification | POST | `/site/<site_id>/notifications` | Yes |
| Update a notification | PATCH | `/notification/<notification_id>` | Yes |
| Delete a notification | DELETE | `/notification/<notification_id>` | Yes |

### Shared errors

Every endpoint can return these. Each section below lists only its own errors.

| Status | Code | When |
| --- | --- | --- |
| 401 | `UNAUTHENTICATED` | The token is missing, invalid or expired |
| 403 | `ACCOUNT_REQUIRED` | The token is valid but has no account. Does not apply to `POST /user` |
| 403 | `ACCOUNT_DELETED` | The caller's account is deleted. `POST /user` returns 409 instead, and `POST /user/restore` accepts the request |

### Add user

`POST /user`

Creates an account for the caller. The email comes from the verified Google token, never the body.

**Request**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| name | string | Yes | 1–100 characters after trimming |
| time_zone | string | No | IANA time zone name. Defaults to `UTC` |

**Response** · `201 Created`

```json
{
  "id": 1,
  "name": "Alice",
  "email": "alice@example.com",
  "time_zone": "America/New_York",
  "created_at": "2026-01-05T14:00:00Z",
  "updated_at": "2026-01-05T14:00:00Z"
}
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 409 | `USER_EXISTS` | An active account already uses this Google account or email, ignoring email case |
| 409 | `ACCOUNT_DELETED` | A deleted account uses this Google account or email. The caller must request restoration |
| 422 | `VALIDATION_FAILED` | A field is missing or breaks a rule |

### Get user

`GET /user`

Returns the caller's own account, including the `id` needed to update or remove it.

**Request** · No body

**Response** · `200 OK`

Returns the user in the same shape as [Add user](#add-user).

**Errors** · Only the [shared errors](#shared-errors)

### Restore user

`POST /user/restore`

Restores the caller's deleted account. The Google token must match its `google_sub`. Sites that were active at deletion resume from `UNKNOWN`.

**Request** · No body

**Response** · `200 OK`

Returns the user in the same shape as [Add user](#add-user).

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 409 | `ACCOUNT_ACTIVE` | The account is not deleted |

### Remove user

`DELETE /user/<user_id>`

Soft-deletes the caller's account. Checks and alerts stop, and the user and site records are kept.

**Request** · No body

**Response** · `204 No Content`

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `USER_NOT_FOUND` | `user_id` is not the caller's own ID, whether or not that user exists |

### Update user

`PATCH /user/<user_id>`

Changes only the fields sent. Omitted fields keep their values. Email is read-only because it comes from Google.

**Request**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| name | string | No | 1–100 characters after trimming, not null |
| time_zone | string | No | IANA time zone name, not null |

**Response** · `200 OK`

Returns the updated user in the same shape as [Add user](#add-user).

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `USER_NOT_FOUND` | `user_id` is not the caller's own ID, whether or not that user exists |
| 422 | `VALIDATION_FAILED` | A sent field breaks a rule |

### Get sites

`GET /sites`

Lists the caller's sites, ordered by `id`. Removed sites are left out.

**Request** · No body

**Response** · `200 OK`

```json
{
  "sites": [
    {
      "id": 7,
      "name": "Client portal",
      "url": "https://portal.example.com/health",
      "schedule": "*/5 * * * *",
      "consecutive_fails_threshold": 3,
      "status": "HEALTHY",
      "last_checked_at": "2026-01-05T14:05:01Z"
    }
  ]
}
```

- `status` is one of the [site statuses](#site-statuses). `UNKNOWN` means no check has completed.
- A caller with no sites gets `200` with an empty `sites` array.

**Errors** · Only the [shared errors](#shared-errors)

### Add a site

`POST /site`

The owner is always the caller. The server sets `consecutive_fails` to 0.

**Request**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| name | string | Yes | 1–100 characters after trimming |
| url | string | Yes | Absolute `http` or `https` URL, at most 2048 characters |
| schedule | string | Yes | Valid five-field crontab expression, evaluated in UTC |
| consecutive_fails_threshold | integer | Yes | At least 1 |

**Response** · `201 Created`

```json
{
  "id": 7,
  "name": "Client portal",
  "url": "https://portal.example.com/health",
  "schedule": "*/5 * * * *",
  "consecutive_fails_threshold": 3,
  "status": "UNKNOWN",
  "last_checked_at": null
}
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 422 | `VALIDATION_FAILED` | A field is missing or breaks a rule |

### Delete a site

`DELETE /site/<site_id>`

[Resets the site](#resetting-a-site), stops its checks and alerts, and removes it from `GET /sites`. Its history is kept.

**Request** · No body

**Response** · `204 No Content`

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was already removed, or belongs to someone else |

### Update a site

`PATCH /site/<site_id>`

Changes only the fields sent. Omitted fields keep their values. The caller cannot set `status` or `consecutive_fails`. Changing `url` to a different value [resets the site](#resetting-a-site).

**Request** · Same fields and rules as [Add a site](#add-a-site), but every field is optional. Null is invalid

**Response** · `200 OK`

Returns the updated site in the same shape as [Add a site](#add-a-site), with its current `status`.

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was already removed, or belongs to someone else |
| 422 | `VALIDATION_FAILED` | A sent field breaks a rule |

### Get a site

`GET /site/<site_id>`

**Request** · No body

**Response** · `200 OK`

Returns the site in the same shape as [Add a site](#add-a-site).

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |

### Get site history

`GET /site/<site_id>/history`

Lists completed checks, newest first.

**Query parameters**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| from | timestamp | No | Inclusive. Defaults to 7 days before `to` |
| to | timestamp | No | Exclusive. Must be after `from`. Defaults to now |
| limit | integer | No | 1–1000. Defaults to 100 |
| cursor | string | No | `next_cursor` from the previous page. Send the same `from` and `to` |

**Response** · `200 OK`

```json
{
  "from": "2026-01-05T00:00:00Z",
  "to": "2026-01-12T00:00:00Z",
  "checks": [
    {
      "scheduled_for": "2026-01-05T14:05:00Z",
      "recorded_at": "2026-01-05T14:05:10Z",
      "succeeded": false,
      "status": "DEGRADED",
      "http_status": null,
      "response_ms": null,
      "failure_reason": "TIMEOUT"
    }
  ],
  "next_cursor": null
}
```

- `from` and `to` select on `scheduled_for`. The response repeats the range it used.
- A range with no checks returns an empty `checks` array. `next_cursor` is null on the last page.

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |
| 422 | `VALIDATION_FAILED` | A query parameter breaks a rule |

### Get site incidents

`GET /site/<site_id>/incidents`

Lists incidents that overlap the range, newest first.

**Query parameters** · Same as [Get site history](#get-site-history), except `from` defaults to 90 days before `to`

**Response** · `200 OK`

```json
{
  "from": "2025-10-14T00:00:00Z",
  "to": "2026-01-12T00:00:00Z",
  "incidents": [
    {
      "id": 12,
      "opened_at": "2026-01-05T14:15:01Z",
      "closed_at": "2026-01-05T15:00:01Z",
      "close_reason": "RECOVERED"
    }
  ],
  "next_cursor": null
}
```

`closed_at` and `close_reason` are null while the incident is open.

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |
| 422 | `VALIDATION_FAILED` | A query parameter breaks a rule |

### Get site trends

`GET /site/<site_id>/trends`

Counts checks by weekday and hour in the caller's `time_zone`, so the dashboard can draw a heatmap.

**Query parameters**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| from | timestamp | No | Inclusive. Defaults to 90 days before `to` |
| to | timestamp | No | Exclusive. Must be after `from`, by at most 366 days. Defaults to now |

**Response** · `200 OK`

```json
{
  "from": "2025-10-14T00:00:00Z",
  "to": "2026-01-12T00:00:00Z",
  "time_zone": "America/New_York",
  "buckets": [
    { "weekday": 1, "hour": 9, "completed_checks": 156, "failed_checks": 14 }
  ]
}
```

- `weekday` runs from 1 (Monday) to 7 (Sunday). `hour` runs from 0 to 23.
- Hours with no completed checks are left out, so the dashboard can show them as "no data" instead of healthy.

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |
| 422 | `VALIDATION_FAILED` | A query parameter breaks a rule |

### Get notifications

`GET /site/<site_id>/notifications`

Lists the site's notification configurations, ordered by `id`.

**Request** · No body

**Response** · `200 OK`

```json
{
  "notifications": [
    { "id": 3, "site_id": 7, "name": "On call", "recipients_emails": ["alice@example.com"] }
  ]
}
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |

### Add a notification

`POST /site/<site_id>/notifications`

Applies to alerts created after this point. If the site has an open incident, the new configuration gets an outage alert immediately, and an [escalation](#notifications) once the incident is more than six hours old.

**Request**

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| name | string | Yes | 1–100 characters after trimming |
| recipients_emails | array of strings | Yes | 1–10 valid email addresses, no duplicates ignoring case |

**Response** · `201 Created`

```json
{ "id": 3, "site_id": 7, "name": "On call", "recipients_emails": ["alice@example.com"] }
```

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `SITE_NOT_FOUND` | The site does not exist, was removed, or belongs to someone else |
| 422 | `VALIDATION_FAILED` | A field is missing or breaks a rule |

### Update a notification

`PATCH /notification/<notification_id>`

Changes only the fields sent. `recipients_emails` replaces the whole list. Unsent alerts go to the new list.

**Request** · Same fields and rules as [Add a notification](#add-a-notification), but every field is optional. Null is invalid

**Response** · `200 OK`

Returns the updated configuration in the same shape as [Add a notification](#add-a-notification).

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `NOTIFICATION_NOT_FOUND` | The configuration does not exist, was removed, or belongs to someone else's or a removed site |
| 422 | `VALIDATION_FAILED` | A sent field breaks a rule |

### Delete a notification

`DELETE /notification/<notification_id>`

Removes the configuration and cancels its unsent alerts.

**Request** · No body

**Response** · `204 No Content`

**Errors**

| Status | Code | When |
| --- | --- | --- |
| 404 | `NOTIFICATION_NOT_FOUND` | The configuration does not exist, was removed, or belongs to someone else's or a removed site |
