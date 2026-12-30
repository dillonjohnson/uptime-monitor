# Milestones

[Learning plan](README.md) · [Working spec](../spec.md)

- [x] 1. Design: spec, data model, API contract
- [ ] 2. Core: check a URL and record the result, test-first
  - [x] Any 2xx is a success, and any other response is a failure
  - [x] A site that never answers is a `TIMEOUT`
  - [x] Every other network error is a `CONNECTION` failure
  - [x] Enforce the 10-second limit
  - [x] Record `response_ms`
  - [x] Status transitions: work out the new status from the old one and a result
  - [x] Replay the Monday timeline in a test, without waiting or using the network
- [ ] 3. Data + API: Postgres, migrations, CRUD endpoints
  - [ ] Centralize soft-delete filtering in the data access layer. Apply
    `users.deleted_at IS NULL` by default to account and site queries,
    including scheduled checks and alerts. Include deleted accounts for
    restoration and enforce email uniqueness across all accounts.
- [ ] 4. Auth: signup, login, per-user monitors
  - [ ] Decide how people log in to a copy they host. The spec's Google-only
    sign-in would make every installer set up a Google OAuth app first.
- [ ] 5. Worker: scheduled checks on a queue
- [ ] 6. Alerts: email on down and recovered
  - [ ] Decide how installers plug in their own email, such as SMTP settings.
    The spec requires a provider that supports idempotency keys.
- [ ] 7. Frontend: dashboard with status and history
- [ ] 8. Ship: Docker, CI/CD, staging and prod
  - [ ] Publish a Docker image and a `docker compose` file that others can deploy
- [ ] 9. Operate: logs, metrics, backups, load test
- [ ] 10. Harden: SSRF protection, rate limits

A milestone is done when Dillon can explain it without notes and has fixed a
bug planted in it. Major decisions get a short note in [`docs/decisions/`](../decisions/):
what was chosen, what was rejected, and why.

## After v1

The longer-term goal is [one place for each user's alerts](after-v1.md)
across uptime checks, Sentry, Datadog and other tools.
