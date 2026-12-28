# 001 · Use a PostgreSQL enum for site status

Use the [`site_status` enum](../spec.md#site-status-enum) directly in
`StatusLog.status`. PostgreSQL enforces the allowed values. The application
decides which transitions are valid.

We considered a `StatusType` lookup table. The five statuses are fixed by
the state machine. Users cannot add statuses, and we have no extra data to
store about each one. A lookup table would add a separate ID and require
a join to read the status name.

Changing the enum requires a database migration. That tradeoff fits
because a new status would also require reviewing the transition rules.
Revisit this choice if users need to define statuses or manage their
properties independently.
