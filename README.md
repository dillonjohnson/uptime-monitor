# Uptime Monitor

Checks URLs on a schedule and alerts you when a site goes down or recovers.
A learning project: Dillon writes the code, Claude/Codex reviews and coaches.

Planned stack: Python + FastAPI, Postgres, React + TypeScript.

[Learning plan](docs/learning/README.md) · [Start with the restart exercise](docs/learning/01-design.md) · [Working spec](docs/spec.md)

## Milestones

- [x] 1. Design: spec, data model, API contract
- [ ] 2. Core: check a URL and record the result, test-first
  - [x] Any 2xx is a success, and any other response is a failure
  - [x] A site that never answers is a `TIMEOUT`
  - [x] Every other network error is a `CONNECTION` failure
  - [ ] Enforce the 10-second limit
  - [ ] Record `response_ms`
  - [ ] Status transitions: work out the new status from the old one and a result
  - [ ] Replay the Monday timeline in a test, without waiting or using the network
- [ ] 3. Data + API: Postgres, migrations, CRUD endpoints
  - [ ] Centralize soft-delete filtering in the data access layer. Apply
    `users.deleted_at IS NULL` by default to account and site queries,
    including scheduled checks and alerts. Include deleted accounts for
    restoration and enforce email uniqueness across all accounts.
- [ ] 4. Auth: signup, login, per-user monitors
- [ ] 5. Worker: scheduled checks on a queue
- [ ] 6. Alerts: email on down and recovered
- [ ] 7. Frontend: dashboard with status and history
- [ ] 8. Ship: Docker, CI/CD, staging and prod
- [ ] 9. Operate: logs, metrics, backups, load test
- [ ] 10. Harden: SSRF protection, rate limits

A milestone is done when Dillon can explain it without notes and has fixed a
bug planted in it. Major decisions get a short note in `docs/decisions/`:
what was chosen, what was rejected, and why.

## After v1

The longer-term goal is [one place for each user's alerts](docs/learning/after-v1.md)
across uptime checks, Sentry, Datadog and other tools.
