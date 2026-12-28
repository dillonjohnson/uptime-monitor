# 1 · Design

[Learning plan](README.md) · [Working spec](../spec.md)

## Next session · What survives a restart?

**Start here, with the spec closed.** A brand-new site has a failure
threshold of three. Two checks fail, then one succeeds. Tell the story out
loud. What did the monitor observe each time? What would the owner see?
How many things would you expect to find in history? Why?

Now take a different site with the same threshold. Read one line at a time.
Use a single clock, one completed check per minute, in order. The restart
fits between checks. Nothing else changed.

| Monday | What happened |
| --- | --- |
| 09:00 | The first check succeeds. |
| 09:01–09:03 | Each check fails. |
| 09:04–09:12 | Each check succeeds. |
| Just after 09:12 | The process restarts. All in-memory information disappears. |
| 09:13–09:17 | Each check succeeds. |
| 09:18 | The check fails. |
| 09:19–09:34 | Each check succeeds. |

**Pause at the restart.** What do you think a fresh worker could tell you
about the site's status and how long it has been there? Save that prediction
in your own words before looking.

Open the spec. Pick one fact the worker needs at 09:13. Point to exactly
where the draft remembers it. If you can't, explain what the worker would
have to guess. A rule about what should happen and evidence that it happened
answer different questions.

**Stop here for the first session.** Explain what one `StatusLog` entry
means in one sentence. Save one unanswered question. You can leave the
tables unfinished.

**On the next pass**, follow the story through 09:18 and 09:34. Then change
only 09:18 to a success. At 09:19, could the restarted worker and a worker
that never stopped disagree? Which fact would settle it? Repeat the
exercise for any open incident and any email the owner might have received.

## Later sessions

Pick one question at a time. Write your own conclusions in the spec. Leave
implementation techniques for the milestone where you can try them.

### 1. History and identity

- Compare one success with ten successes in a row. Could the records look
  identical? Which of your history, latency and trend questions could you
  still answer? What would you lose by keeping fewer observations?
- Try one site at two instants, then two sites at the same instant. Read
  your draft keys literally. Which histories would the database accept?
  How would you recognize a repeat of the same observation?
- Cover the history and explain the current status. Now cover the current
  status and reconstruct it from history. Where could those answers differ?
  Which is authoritative after a crash? Compare the cost at read and write time.
- Explain the difference between the vocabulary of possible statuses and
  one site's history. For an enum and a lookup table, walk through adding,
  renaming and retiring a name while old history is still readable. Where
  is uniqueness enforced? Who is allowed to change the vocabulary?

**Read after trying** · PostgreSQL on [enums](https://www.postgresql.org/docs/current/datatype-enum.html)
and [keys and constraints](https://www.postgresql.org/docs/current/ddl-constraints.html).
Find one restriction that matters to your choice. Defend the other option
before deciding. If the distinction is fuzzy, try the
[print shop exercise](practice.md#1-a-type-or-a-record).

### 2. Check results, incidents and time

- A check gets a response, the next times out, and the next never runs.
  Which are completed checks? Define success, the timeout boundary and
  the meaning of a missed observation. What can an HTTP response prove
  about the application?
- Revisit the transition table with a threshold of one. Are the guards
  exhaustive and mutually exclusive? When does each counter change?
- Return to 09:04. Vary just one thing at a time. What if the next observation
  comes 20 minutes later? What if a success occurs exactly 15 minutes later
  with successful checks throughout? Which answers follow from the spec?
- Sketch a longer incident. What starts the six-hour clock? What if it
  expires during recovery, between scheduled checks, or exactly when a
  qualifying success arrives? Separate the settled rule from any tie you
  still need to resolve.

**Bring to review** · A timeline another person can read without asking
what you meant by “down.” Ask them to identify the first observation,
the incident boundaries and any time the actual site condition is uncertain.

### 3. Email and recipients

- Draw one site with two email configurations. What distinguishes them?
  Can recipients overlap? How does “one alert” translate into messages
  for the people involved?
- Walk through a refusal, a timeout with an unknown outcome and a partial
  success. What evidence justifies each word you use about delivery? What
  may be retried, how often, and what ends the attempt?
- Compare a failed recovery with a genuinely new incident soon after a
  confirmed recovery. Does the earlier idea of a 30-minute cooldown still
  belong? What would the owner miss? Treat it as an open question.

**Bring to review** · Tell the same story from the owner's, worker's and
mail provider's viewpoints. Mark where their knowledge differs. Keep v1
email-only.

### 4. Ownership and lifecycle

- Read the exclusion about who can log in alongside the per-user milestone.
  How would you explain access to a signed-out visitor, the site's owner
  and a second account? Who can cause the monitor to contact a URL?
- Before deleting an account, remove one of its two sites. Restore the
  account. Which evidence distinguishes the sites? What happens to its
  existing login, queued work, open incident and pending mail?
- Which facts about an account can change, and which must remain unique
  after deletion? What could the database reject even if the API forgot?

**Bring to review** · Trace an allowed action, a denied action and a
restoration. Name the visible outcome and any background effects for each.

### 5. API contract

Start with one owner trying to register a site and find out whether it has
been checked. Play both halves of the conversation. Then work through the
remaining v1 user actions in the [spec](../spec.md).

For each interaction, explain who can ask, the method and path, the
request, the response and errors. Which details can the caller supply?
What does the caller learn if the site has no history, belongs to someone
else, or changed since the last read? How would a caller request a week of
history and know which times it covers?

**Bring to review** · Hand the contract to a reviewer playing the dashboard.
Can they narrate the Monday story, including missing information, without
reading your data model? Revise the first ambiguous exchange they find.

## Explain it without notes

Take one changed assumption and follow it from observation through stored
facts, incident, email and API response. Point out a v1 exclusion and a
decision you would reconsider with different evidence. Then use the
[milestone review](README.md#finishing-a-milestone).
