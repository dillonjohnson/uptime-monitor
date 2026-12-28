# 2 · One check at a time

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Turn a sentence about the product into observable Python
behavior. Learn to tell a fact about a remote site from a decision your
monitor made about it.

## First sitting

Pick the smallest check result you can explain to a user. Before choosing
a library, say what your code must be told and what you should be able to
observe afterward. What would change if you used a different HTTP client?

Write one behavior test yourself. Explain its failure before adding code.
Make the smallest change that satisfies it, rerun it and compare with the
original failure. Did the message distinguish a broken rule from a broken
test setup? Keep this first exercise local, with a controlled target.

## Build on it

1. **Observe.** Compare a response you classify as unsuccessful with a
   connection that yields no response. What can you truthfully record about
   each? Where does the timeout start? Pick a way to inspect a recorded
   result before a database exists.
2. **Decide.** Now hide the HTTP client. Walk your own examples through
   the transition table, including the count just before and just after
   the observation. Which choices need the previous status? Which need
   elapsed time? What would force you to make a network request twice?
3. **Control time.** Explain how you could repeat Monday in seconds and
   still learn something about a 15-minute window. What does advancing
   one check at a time assume about the schedule? Change its frequency.
4. **Keep effects visible.** At what point can you say an alert is due?
   What part of that claim can you demonstrate before a queue, database
   or email provider exists? Identify who controls a requested URL and
   keep all practice traffic inside your own isolated exercise.

## Show the reviewer

Narrate one failing example from the first prediction through the observed
failure and repair. Replay a section of Monday without sleeping or using
a live site. Explain what the controlled example leaves unproven. Ask the
reviewer to change one input without telling you which rule they have in mind.

**If you have time** · Imagine a library upgrade changes the words in a
network error. Which of your assertions still describe the user's experience?

**Read when needed** · Compare the [HTTP status code definitions](https://www.rfc-editor.org/rfc/rfc9110.html#section-15)
with the rule you chose. Once your examples repeat, read [pytest on
parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)
and decide which repetitions express the same behavior.
