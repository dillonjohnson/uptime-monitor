# 9 · Who monitors the monitor?

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Diagnose a user-visible symptom, measure capacity and show that
you can recover. Use only disposable data, local or isolated staging targets
and captured mail. Agree on a small workload and a stopping condition before
generating traffic.

## First sitting

It's 09:20. The dashboard last changed at 09:03. Nobody has received mail.
Write down three possible explanations, each involving a different part
of the system. Which one observation would best separate them? If your
monitoring pipeline stopped too, where could you look independently?

## Build on it

1. **Logs and metrics.** Trace one scheduled occurrence to its result,
   incident, captured mail and dashboard. Now consider a whole hour. Which
   question needs an individual record, and which needs a count or a time
   distribution? What should stay private? Could you tell a quiet site
   from a scheduler that stopped producing work?
2. **Capacity.** Predict the checks due over ten minutes from a small set
   of schedules. Stagger them across minute marks, then schedule the same
   number for one minute mark. Measure how late checks become and how long
   the queue takes to drain. If latency rises, which component would you
   investigate first? Explain the point at which you'd stop the exercise.
3. **Restore.** Decide how long recovery can take and how much history
   you can afford to lose. Take a backup of disposable data between
   two known observations. Predict the cutoff. Restore into a fresh isolated
   environment with outbound effects disabled. Look for the two observations,
   one open incident and one deleted account. Measure elapsed time and
   the actual gap. What work could resume or repeat if you turned workers
   and mail back on?
4. **Write for tomorrow.** Leave yourself a short response guide for the
   09:20 symptom. Start with what the user sees, the first observation
   that narrows the cause, a safe response and what would prove recovery.
   Hand it to someone else or try it cold at the next session.

## Show the reviewer

Revisit your first 09:12 restart prediction, this time with the database
restored from an earlier point. Identify what you can reconstruct, what
you lost and what a recipient might know that you don't. Compare observed
recovery with the targets you chose. Explain which measurement would
change your decision to release.

**Stretch** · How could you know the alerting system was unavailable if
it was also the only way to tell you?

**Read when needed** · Use [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)
to critique one noisy signal. Compare the assumptions of the approaches
in [PostgreSQL backup and restore](https://www.postgresql.org/docs/current/backup.html)
against the loss you measured.
