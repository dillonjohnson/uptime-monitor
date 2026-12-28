# 5 · Scheduled work and queues

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Reason about one scheduled check when several processes can
work on it. Idempotence is the property that repeating an operation has
the same intended effect as doing it once. Decide exactly which effect
you mean each time you use that word.

## First sitting

Draw a scheduler, a queue and a worker on paper. Move a slip marked
“Monday 09:03” between them. Stop after each handoff. Who knows the
check is due? Who knows it started? Who knows the result was recorded?
What could the next person reasonably do if the previous one disappeared?

Use that drawing to compare queue choices. Which guarantees can you
demonstrate locally? Which ones are you assuming? Save the tradeoff in
a decision note before committing to a dependency.

## Build on it

1. **Time.** Pick a crontab entry and predict the next few runs by hand.
   Whose time zone applies? Label scheduled time, start, observation and
   processing time. Where would a slow worker change what the owner sees?
2. **Repetition.** Run one local check through the queue. Now imagine
   completion was recorded but the queue never learned that. Compare a
   repeat delivery with two genuinely consecutive checks. What if two
   schedulers issued the same occurrence? Draw or revisit the two-worker
   race from milestone 3. Where does the difference matter?
3. **Order.** Let a slow check finish after the following one. Which result
   affects the failure count and the dashboard? What if the site changed
   its schedule or threshold while the first check waited?
4. **Time without work.** Pause scheduling during recovery, then during a
   long incident. What happens to missed runs? Who notices the six-hour
   escalation is due if there is no new result? What if the account was
   deleted after the work was queued? Return unresolved behavior to the spec.

## Show the reviewer

Trace one scheduled occurrence across a local restart. Point to evidence
of how many times work ran and how many outcomes were recorded. Explain a
case where these counts could differ. Hand the reviewer a symptom such
as stale history and ask which single observation they want next.

**Stretch** · A local clock repeats an hour. Which two occurrences could
look identical, and what would you tell an owner who chose that schedule?

**Read when needed** · Use the opening discussion of failures in
[Distributed Periodic Scheduling with Cron](https://sre.google/sre-book/distributed-periodic-scheduling/)
to identify one tradeoff that applies at your scale and one you can ignore.
