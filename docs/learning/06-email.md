# 6 · Email under uncertainty

[Learning plan](README.md) · [Notification rules](../spec.md#notifications)

**Skill** · Explain the difference between deciding someone should be told,
attempting to tell them and having evidence of the outcome. A timeout
describes what the caller observed. What else might have happened?

## First sitting

Use the [Monday story](01-design.md). Put the owner, the monitor and a
pretend mail service on separate pieces of paper. Write only what each could know
at the instant the service receives a message. Cover its reply. Tell two
different stories consistent with what the monitor saw.

## Build on it

1. **Intent.** At 09:03 the incident is saved and the process stops before
   it contacts anyone. After restart, how would you distinguish mail still
   due from an attempt that might have gone through?
2. **Timing.** Mark when outage and recovery mail become due on Monday.
   Sketch a separate incident that stays open past six hours for the
   escalation. Compare a failed recovery with a new outage after confirmed
   recovery. Which promises apply per incident, configuration or recipient?
3. **Delivery.** Send only to a local mail capture tool. Pick two email
   configurations belonging to one site. What can't captured mail prove?
   Now imagine on paper that one destination accepts a message and another
   refuses it. What could you tell the owner? What if the same address
   appears in both configurations?
4. **Retries.** Compare confirmed refusal, an unknown outcome and a
   worker restart after acceptance. Explain which failures merit another
   attempt, the cost of waiting, and when to stop. Which duplicate or
   missed message is still possible under your chosen provider's guarantees?
5. **Stale work.** While a retry waits, let the site recover. Then try a
   different variation where the owner removes a recipient or deletes and
   restores the account. What should still be sent? When is that decision
   made? Keep a record of any newly discovered product question.

## Show the reviewer

Cover one reply again. Reconcile the incident history, attempts and
captured mail for each intended recipient. For each conclusion, point
to evidence or say what remains unknowable. Compare your original restart
prediction with what you can show today.

**Stretch** · The incident is still in recovery at six hours. Which
deadline, state and delivery evidence matter if two workers are available?

**Read when needed** · Compare [SMTP responsibility after acceptance](https://www.rfc-editor.org/rfc/rfc5321.html#section-6.1)
with the evidence your chosen mail interface actually exposes. Read the
retry discussion in [Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/)
and explain one way a retry could make an outage worse.
