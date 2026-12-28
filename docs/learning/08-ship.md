# 8 · Rehearse a release

[Learning plan](README.md) · [Monday timeline](01-design.md)

**Skill** · Take a known change from a clean checkout to a running
environment, then reverse it. Explain the difference between a build
that passed checks and a release that is safe for its users.

**Setting** · A private local staging environment is enough. Use synthetic
accounts, controlled destinations and captured email. Rehearse the
production procedure here. I recommend making the live release decision
after practicing recovery and hardening in milestones 9 and 10.

## First sitting

Pretend your laptop is gone. List what a clean environment would need
to run one check and display its outcome. For each item, say who supplies
it, how you know which version you got and what would happen if it were
absent. Try the exercise from a clean checkout. Keep secrets and personal
data out of the exercise record.

## Build on it

1. **Package.** Draw the boundary of each Docker image. Which choices
   happen at build time, which at startup, and which data must outlive a
   container? Replace one running component and compare your prediction.
2. **Automate.** Pick one small change. Follow it from commit through
   continuous integration to a staged deployment. What failures should
   stop promotion? How would you tell whether the running artifact is the
   one that passed? What can only be learned after it starts?
3. **Change versions.** Draw the old and new API, worker, queued work and
   database versions that might coexist. Pick one mixed combination. Can
   it read the same history? What happens to work accepted just before
   the change? Which data changes would outlast a rollback?
4. **Reverse.** Choose a symptom that would make you stop a release. Run
   the reversal in staging. Revisit an open incident on both sides of the
   change. What information would you need to choose between rolling back
   the code and repairing data?

## Show the reviewer

Hand over your short release instructions. Pick a version, a piece of
persisted history and a captured message. Show how to trace all three to
the rehearsal. Name one reason you'd still hold a release even with a
passing pipeline.

**Stretch** · Lose the terminal that started the deployment. What would
another operator inspect before deciding whether to continue?

**Read when needed** · Contrast one local assumption with [Docker build
practices](https://docs.docker.com/build/building/best-practices/). Pick one
idea from [Release Engineering](https://sre.google/sre-book/release-engineering/)
that a one-person project can afford.
