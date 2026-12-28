# Uptime Monitor

Checks URLs on a schedule and alerts you when a site goes down or recovers.
A learning project: Dillon writes the code, Claude/Codex reviews and coaches.

Planned stack: Python + FastAPI, Postgres, React + TypeScript.

## Milestones

- [ ] 1. Design: spec, data model, API contract
- [ ] 2. Core: check a URL and record the result, test-first
- [ ] 3. Data + API: Postgres, migrations, CRUD endpoints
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
