# After v1 · One place for my alerts

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Goal** · Each person can bring together uptime, Sentry, Datadog and
eventually other tools. When something goes wrong, they can find out
what needs attention, why they were notified and where to investigate.

Try this as a second experiment after the ten uptime milestones. Keep v1
focused on scheduled checks and email. Start by drawing the experience
you want, then learn one source at a time. These are proposed learning
steps. You still choose how the product works.

## Start with a noisy Monday

Alice runs Checkout. Bob runs a different application also named Checkout.
Both use their own provider accounts. Add these fictional observations to
[Monday's uptime checks](01-design.md). Times below are when the inbox
hears about them. On the first pass, stop at 09:07 and predict only what
each person sees in the inbox.

| Time | Incoming information |
| --- | --- |
| 09:01 | Sentry reports a new Checkout exception for Alice. |
| 09:02 | A Datadog latency monitor alerts for Alice's Checkout. |
| 09:03 | Alice's uptime monitor records its third consecutive failed check. |
| 09:04 | The same Datadog delivery arrives again. |
| 09:05 | Sentry reports a similar exception for Bob's Checkout. |
| 09:06 | Alice's Datadog monitor reports recovery. |
| 09:07 | A delayed update arrives about Alice's Sentry issue. It occurred at 09:02. |
| 09:18 | Alice's uptime check fails again. |
| 09:34 | Alice's uptime check succeeds. There is no further Sentry news. |

**First sitting** · Draw just Alice's inbox at 09:07. Pick the first thing
you would investigate. How many different problems might she have? Which
facts support grouping two reports together? What could you hide by
grouping them incorrectly? Now draw Bob's view. Cover their names and
explain why the views must differ.

**Next sitting** · Continue to 09:34. Compare what belongs in the inbox
with what warrants interrupting someone by email. Imagine the provider also
emailed Alice. What would she consider a duplicate, and which messages
can your application actually control?

## Proposed learning sequence

Take each phase on its own branch when you're ready. Use synthetic events
and captured mail first. Reuse the [review routine](README.md#finishing-a-milestone).

### A. Learn one external source

Pick the provider that would save you the most daily switching. Does the
owner want every change to an issue, the times a configured alert rule
fires, or both? Follow one such report into one user's view. Compare
waiting for a webhook, where the provider calls you, with periodically
asking for updates.
What happens during a gap in communication? Which options does this
provider offer for the event you actually want?

Read only the relevant provider guide when you decide. For Sentry,
compare [integration permissions](https://docs.sentry.io/integrations/integration-platform/),
[webhook delivery](https://docs.sentry.io/integrations/integration-platform/webhooks/)
and [changes to an issue](https://docs.sentry.io/integrations/integration-platform/webhooks/issues/).
For Datadog, look for alert transitions, identity and retry behavior in
the [webhook guide](https://docs.datadoghq.com/integrations/webhooks/).
Which promises come from the provider and which would be yours?

**Show** · Trace one synthetic report back to the original issue or
monitor. Identify what the source knew, what arrived and which parts you
would be comfortable retaining or displaying.

### B. Give each user control

Who can connect an organization or project? What permission lets the
person installing it share its alerts with a particular account? How do
you establish who sent a report and separately decide who may see it?
What if an installation covers projects that person should never see?

Walk through disconnecting a source while mail is pending. Compare that
with the user deleting and later restoring their account. What access,
historical information and credentials should survive? What requires
fresh permission? Keep real accounts and secrets out of practice data.

**Show** · Put Alice and Bob in the same provider organization with access
to different projects. Explain each person's allowed data and side effects
before, during and after one disconnect. Can a recipient of Alice's uptime
emails also see private project details? What establishes that permission?

### C. Add a second source and challenge your assumptions

Repeat phases A and B with the other provider. Disconnect one while the
other keeps sending. What can each user still see? Where did the first
provider's vocabulary leak into the design? Compare a repeated delivery, a deliberate
reminder, a reopened issue and two tools observing a potentially shared
problem. When would you combine items, link them or keep them separate?

Set aside the monitor's five statuses for a moment. What does a resolved
issue say about availability? What does a passing check say about a slow
checkout? If two tools disagree, which parts of the disagreement should
remain visible? Could a useful report arrive without any site at all?

**Show** · Reorder two arrivals on Monday. Explain what changes about the
inbox, the source histories and the emails. Say what you can no longer
reconstruct if you throw away a distinction.

### D. Decide when to interrupt someone

Imagine an alert worth waking Alice up for that Bob could leave until
morning. Explore one change at a time, such as severity,
destination, a quiet period or acknowledging a message. What does
acknowledgment mean for the underlying problem? Which choices, if any,
should affect the upstream tool?

**Show** · For one email sent and one deliberately withheld, explain whose
preference applied, what triggered the decision and how the owner could
find the original report. Compare the number of interruptions with the
number of distinct problems still discoverable.

### E. Operate the inbox

One connection goes quiet while another gets noisy. How can you
distinguish “no problems” from “no information”? What if a user loses
permission, a provider changes its message format or your own service is
down? Which information could you recover later? Who would notice that
the only place you look for alerts had failed?

**Show** · Rehearse a bounded interruption with synthetic traffic. Reconcile
missing and repeated reports, identify any uncertainty and show what an
unaffected user experienced. Explain how a person could investigate a gap
without relying entirely on the inbox.

## Did one place actually help?

Ask a reviewer to invent a short story and privately mark the independent
problems, expected actions, repeated messages and relationships a reader
couldn't know. Give a reader the same story twice, first as separate
source histories and then through your inbox. Reverse the order with a
fresh story to check how much familiarity helped. Compare time to find
the first action, missed problems, interruptions, incorrect groupings
and how often the reader needed another tool just to understand an alert.
Treat any disclosure across accounts as a reason to stop and investigate.

For the final explanation, pick a third source without building it.
Describe which assumptions still hold, which would change, and one
feature you would deliberately leave out. That's the evidence for deciding
whether a shared integration design is worth maintaining.
