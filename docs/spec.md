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

### Site statuses

- `UNKNOWN` — The site has no completed checks yet.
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

### Notifications

- V1 sends notifications by email only. Send an outage email when an incident opens.
- A site can have multiple notification channels. Each configuration belongs to one site.
- Retry failed sends.
- Keep the same incident open throughout recovery. A failed recovery does not trigger another outage alert.
- Escalate once when an incident has been open for six hours, even if the site is recovering.

## Data model
<!-- Tables, columns, types, and how they relate. -->
### Users

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| name | varchar | NOT NULL |
| email | varchar | NOT NULL, unique index on `lower(email)` |
| password_hash | text | NOT NULL |
| created_at | timestamptz | NOT NULL |
| updated_at | timestamptz | NOT NULL |
| deleted_at | timestamptz | NULL |

Store the encoded Argon2id hash, including its salt and parameters, in `password_hash`.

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

- `schedule` is a crontab expression.
- `consecutive_fails_threshold` sets the number of consecutive failures required to open an incident and send an outage alert. `consecutive_fails` tracks the current count.

### Account deletion and restoration

- Soft deletion sets `users.deleted_at` to the deletion time. Keep the user and site records.
- Require `users.deleted_at IS NULL` for sign-in, account access and monitoring. Skip checks and alerts for deleted accounts.
- Keep the unique email index across all accounts. A deleted user must request restoration to reuse the account.
- Restoring an account clears `users.deleted_at`. Previously monitored sites resume automatically on their schedules. Sites already removed before account deletion stay inactive.

### Notifications
| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| recipients_emails | array[varchar] | NOT NULL |
| site_id | bigint | NOT NULL REFERENCES sites(id) |

### Incidents

One row exists because a site went down once.

| Column | PostgreSQL type | Constraints |
| --- | --- | --- |
| id | bigint | PRIMARY KEY |
| site_id | bigint | NOT NULL REFERENCES sites(id) |
| opened_at | timestamptz | NOT NULL |
| closed_at | timestamptz | NULL while the incident is open |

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

```sql
CREATE TYPE alert_kind AS ENUM ('OUTAGE', 'ESCALATION', 'RECOVERY');
```

- `UNIQUE (incident_id, notification_id, kind)` allows one alert of each kind per configuration and incident.
- Create outage and recovery alerts in the same transaction that opens or closes the incident.
- After a restart, alerts with `sent_at IS NULL` still need sending.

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
| recorded_at | timestamptz | NOT NULL |
| status | site_status | NOT NULL |

The composite primary key `PRIMARY KEY (site_id, recorded_at)` allows
one entry per site at a given instant.

### Data model decisions and open questions

#### Status and history

- How will the worker determine the current status after a restart? Compare reading the latest log entry with storing the current status on the site.
- Could two distinct entries for one site share the same recorded time? If so, how should the log distinguish them?
- Does the log record every check or only transitions? Where can you find individual results and response times?
- How will you tell when recovery began?

#### Email and retries

- What distinguishes two email channels on one site? Can each have multiple recipients?
- Is delivery confirmation in scope for v1? What evidence would justify setting `delivered_at` beyond the provider accepting a send request?
- Which failures should trigger retries, how long should retries wait, and when should they stop?
- If the worker restarts after sending an email, how will it avoid duplicate outage, recovery and escalation emails while still retrying failed sends?

## API
<!-- Method, path, request, response, and errors for each endpoint. -->
