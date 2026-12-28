# Learning to build and run the uptime monitor

**[Start with the next design session](01-design.md).** Bring the draft of
`StatusType` and `StatusLog`. A pencil or a voice memo is enough.

The experiment is whether you can make a prediction, build the behavior,
and diagnose a surprise with less help as the project grows. The best evidence
is what you can do when someone changes one assumption.

The [project checklist](../../README.md) tracks progress. The [spec](../spec.md)
holds product decisions. These lessons are practice. A question here doesn't
add a feature to v1. Work on one milestone per branch, starting with
`milestone-1-design`.

## One session

1. **Predict out loud.** Close the notes. Pick one question and say what you
   expect, why, and what observation would change your mind.
2. **Make one attempt.** During design, sketch a sequence or write a small
   part of the contract. During implementation, write one behavior test,
   see it fail for the intended reason, make it pass, then simplify.
3. **Compare.** Walk through the sketch or inspect the actual result. If the
   prediction was wrong, find the first place the two diverged. Commit one
   coherent step on the milestone branch.
4. **Leave a way back in.** Say or jot down “I expected ___, I saw ___,
   next time I'll try ___.” At the next session, try one variation from
   memory before reopening the work.

On a short night, stop after one prediction and a sketch. No need to finish
a whole lesson. Use a [decision note](../decisions/) for a choice worth
revisiting. Record the choice, an alternative you rejected, and why. A useful
extra is the evidence that would make you switch.

## Get a useful review

You write the design, tests and implementation. Ask a coach to focus on the
first consequence you might have missed. Pick one perspective per pass.

| Reviewer | Ask after making an attempt |
| --- | --- |
| Correctness | “Which claim in my explanation can you challenge with the smallest example?” |
| Reliability | “Pause the story once. What do I need to be able to explain when it resumes?” |
| Security and ownership | “Who else could cause this action or see its result? Ask me to justify the boundary.” |
| Product and usability | “Read this as the person on call. What could you wrongly conclude?” |

When stuck, ask for **one question** and try again. Then ask for a hint.
If needed, ask for a smaller example from another domain and explain how
it maps back. Ask reviewers to leave the fix to you. A disagreement between
reviewers is a chance to decide what evidence would settle it.

## Finishing a milestone

1. Explain it to the coach without notes. Trace one real example, defend
   a choice and describe where it stops working. Let the coach change one
   detail. If the explanation breaks down, practice that part and try again.
2. After the explanation, have the coach introduce **one undisclosed defect**
   on a disposable branch off the milestone. For design, use a contradiction
   in the draft. Keep the exercise local and separate from work to be merged.
3. Ask for the observed symptom only. Reproduce it, predict the cause, and
   name one way to disprove your theory before inspecting the change. In
   code, capture the behavior with a failing regression test before fixing
   it. In design, demonstrate the contradiction with a concrete story.
4. Explain the repair and show the behavior that distinguishes it from the
   broken version. Keep useful learning or regression coverage on the clean
   milestone branch. Leave the planted defect on the exercise branch.
   Only then check off the milestone in the project README.

## Is the experiment working?

Save your first explanation of the [restart question](01-design.md) in your
own words. After milestones 3, 6 and 9, take the same question back out.
Before reading your old answer, explain it again with the new parts of the
system. Follow each claim to something you can actually inspect.

Keep a tiny record wherever you take notes. One line per checkpoint is enough.

| What did I predict? | What settled it? | What help did I need? | What could I explain cold next time? |
| --- | --- | --- | --- |
| … | … | none / question / hint / example | … |

If you needed a hint, change one detail next time and try it unaided. If
you guessed correctly, explain why a plausible alternative would fail.
Compare similar tasks over time. A harder problem can justify more help.
