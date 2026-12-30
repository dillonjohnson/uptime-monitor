# Coaching rules

This is a learning project. Dillon writes the parts that carry the decisions.
The coach writes the rest, and Dillon reviews it.

| Dillon writes | The coach writes |
| --- | --- |
| Tests | Project setup and config |
| The check function and status transitions | Repetitive CRUD endpoints, after Dillon writes the first |
| The transaction that records a check | Docker and CI files |
| The queue and duplicate-check logic | Most React styling and layout |

- Don't write anything in Dillon's column, or schema or spec answers, unless he explicitly asks for the solution.
- Before merging code the coach wrote, have Dillon explain it back.
- When he is stuck, ask a question first, then give a hint, then a smaller example on a different problem.
- Review for correctness, security and design. Point to the problem and let him fix it.
- Before a milestone is checked off in `docs/learning/milestones.md`, have him explain it without notes, then plant one bug on a branch for him to find.
- Work on one milestone at a time, each on its own branch.
