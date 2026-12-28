# When a concept is hard to picture

[Learning plan](README.md)

Use one exercise after trying the project question. Make a prediction
before opening a hint. Try again before opening the example. Then close
the page and explain where the analogy breaks down in your own project.

## 1. A type or a record?

*Design and data.* A print shop accepts three paper finishes. What might
change about a finish other than its name? Which future change would
make you reconsider how to represent the choices?

<details>
<summary>Hint</summary>

Imagine introducing a fourth finish. Who should be able to do that? What
must happen to old invoices if the shop later stops selling it?

</details>

<details>
<summary>Smaller example</summary>

A PostgreSQL **enum** defines a type with a named, ordered set of legal
values. A game piece might face north, east, south or west. A label outside
that vocabulary can't be stored as that type. Changing the vocabulary is
a change to the type itself.

A **lookup table** holds the choices as records. Consider the rooms in a
board game. A room can have its own name, capacity and artwork. A piece
can refer to a room, and the room can be described independently. This
approach also needs rules about which records are valid and who may edit
them.

Return to the print shop. What do you gain and what gets harder with each
choice? Find one change that's awkward for an existing
[PostgreSQL enum](https://www.postgresql.org/docs/current/datatype-enum.html).

</details>

## 2. What can you reconstruct?

*Design and persistence.* A music school displays “4 lessons completed in
the last four weeks.” Did the student complete a lesson each week?

<details>
<summary>Hint</summary>

Try to tell two stories with different answers and the same final display.

</details>

<details>
<summary>Smaller example</summary>

A library sees that a reader currently has two books. They could have
borrowed both today and returned none this week. They could also have
borrowed ten last week and returned eight this week. The count supports
a question about current holdings.
It cannot settle how many books the reader returned this week.

This gives you a way to challenge a design. If two histories produce the
same retained facts but require different answers, something is missing
for that particular question. Decide whether the question matters before
deciding to keep more data.

</details>

## 3. Interrupted or simultaneous?

*Database and worker.* Two clerks each see the last seat available. Each
also needs to record a reservation and issue a receipt. What can go wrong
if one clerk is interrupted halfway? What can go wrong if both finish?

<details>
<summary>Hint</summary>

Draw one clerk acting alone and stop them halfway. Then draw two clerks
who both read first and finish later. Compare the problems.

</details>

<details>
<summary>Smaller example</summary>

Suppose a game transfers a token by removing it from one inventory and
adding it to another. **Atomicity** asks whether a half-completed transfer
can be left behind. **Isolation** asks how two simultaneous transfers
can affect what each sees and does. Even if each change is saved in full,
you still need to reason about what happens when both players try to
claim the same token.

Now imagine a printer outside the database prints a ticket halfway
through. What can undoing the database changes actually reverse?

</details>

## 4. Did it happen twice?

*Queues and email.* A radio operator asks a teammate to move a marker
forward one square. There is no reply. What could happen if the operator
repeats the request?

<details>
<summary>Hint</summary>

Lose the instruction in one story. Lose only the acknowledgment in another.
What does the operator hear in each?

</details>

<details>
<summary>Smaller example</summary>

“Turn the lamp on” and “toggle the lamp” can both light a dark room.
Repeat each instruction with nobody else touching the switch. The first
leaves the lamp on. The second leaves it off. The first operation is
**idempotent** with respect to the final light setting.

Now imagine the switch rings a bell every time it receives an instruction.
The light can be unchanged even though the bell rang twice. Which effects
are you promising to control?

</details>

## 5. What is the denominator?

*Dashboard and operations.* A shop reports twice as many defective items
this Monday as last Monday. What would you ask before concluding quality
has fallen?

<details>
<summary>Hint</summary>

Change the number inspected. Then change which part of the day was sampled.

</details>

<details>
<summary>Smaller example</summary>

An editor found 3 errors in 100 pages last week and 6 in 300 pages this
week. The count doubled. The rate dropped from 3 to 2 errors per 100
pages. If this week's sample excluded the hardest chapter, even the rate
may give a misleading impression of the whole book.

Which quantity describes the editor's workload? Which might help judge
quality? What does neither tell you?

</details>

## 6. Same delivery, same event, same cause?

*Email and the future inbox.* A school receives two reports about a
late bus and a third about a road closure. How many separate problems
should it investigate? What evidence would change your answer?

<details>
<summary>Hint</summary>

Distinguish a forwarded copy, a second eyewitness and a possible explanation.

</details>

<details>
<summary>Smaller example</summary>

A train station receives the same weather bulletin twice. A driver
independently reports reduced visibility. Both reports might concern one
storm. They can still matter for different decisions. A later all-clear
from the driver concerns that driver's location. It says little about
the entire network.

Explain what you risk by hiding one report and what you risk by treating
every arrival as a separate emergency.

</details>
