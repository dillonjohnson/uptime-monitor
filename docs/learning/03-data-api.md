# 3 · PostgreSQL and the API

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Make a contract survive a process restart, a bad request and
another writer. Explain which guarantees come from Python, FastAPI and
PostgreSQL.

## First sitting

Pick one action from your contract. Play the client, then the server, then
the database. At each boundary, ask “What am I assuming the previous step
already checked?” Pick one assumption and find a way to challenge it in a
disposable local database. Predict which layer will notice.

## Build on it

1. **Migrations.** Practice starting empty and upgrading a populated copy.
   What does a new database fail to tell you about old records? Pick a
   piece of history and follow it through the change. Explain how you'd
   recover from an interrupted migration before trying it.
2. **API behavior.** Take one site from creation through reading, changing
   and removing it. Compare what the client sees with the actual stored
   facts. Where can an invalid value, missing resource or competing edit
   produce a misleading response? Work through the remaining create, read,
   update and delete operations. Use local, synthetic accounts until auth.
3. **Access to data.** Trace an ordinary account query, a site query and
   the restoration path through your centralized soft-delete filtering.
   Which callers need an exception? Revisit case-insensitive email reuse,
   a previously removed site, and the future scheduler and mail readers.
   How could a new caller accidentally include a deleted account?
4. **Durability.** Stop at 09:12. Restart with only persisted information
   and compare the next decision with an uninterrupted run. If a process
   dies halfway through recording a check, which facts must agree? Show
   where a transaction begins and ends in your own design.

## Show the reviewer

Have someone pause the Monday replay at a moment of their choice. Explain
what the API knows from stored evidence. Compare with your first explanation
from milestone 1. Name one invalid history your design prevents and one
it still relies on the application to prevent.

**Stretch on paper** · Two workers both see a count one short of the
threshold. Draw their reads and writes in time order. Does your answer
change if both were handling the same check? Save that drawing for milestone 5.

**Read when needed** · Find the difference between a failed operation and a
partially saved one in [PostgreSQL transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html).
Use [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html)
for the two-worker drawing and [FastAPI errors](https://fastapi.tiangolo.com/tutorial/handling-errors/)
for the client view.
