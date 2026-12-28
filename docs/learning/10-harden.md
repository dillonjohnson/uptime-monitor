# 10 · Bound the work and make a release decision

[Learning plan](README.md) · [Original problem](../spec.md#problem)

**Skill** · Explain what authority a user gives the monitor, where that
authority ends and how the system stays useful under pressure.

## First sitting

Draw the route from a user entering a URL to a worker making a network
request. Label what the user controls and what the service can reach.
Server-side request forgery (SSRF) is a risk when someone can induce the
service to send an unintended request. Who decides where the worker is
allowed to connect? Who enforces the decision at the time it matters?

Practice only with an isolated local simulation, synthetic destinations
and bounded workloads. No probing of real services is needed.

## Build on it

1. **Destination policy.** Describe the destinations your monitor should
   be able to reach and the ones it should refuse. Walk through saving a
   site, waiting in a queue and making a request. What if the actual
   destination changes between steps? Which independent control could
   still limit the worker's reach if one check failed?
2. **Rate limits.** Compare repeated incoming requests with the background
   work one saved schedule can generate in an hour, including retries and
   mail. Which costs keep growing after the user closes the browser?
   Compare limits per account, per destination and across the service.
3. **Privacy and ownership.** Follow one private URL and one recipient
   through API responses, jobs, logs, charts, captured mail and restored
   backups. Where is each actually needed? Revisit deletion while work
   is queued and the first run after restoration.
4. **Evidence.** Use safe local stand-ins to demonstrate an allowed
   operation, a policy refusal and a bounded workload. Show what a second
   owner can still do while a limit applies. Can you tell why something
   was refused without revealing private information? Which
   assumptions can only be evaluated against the deployment environment?

## Show the reviewer

Make the case for releasing or holding. Reuse your staging rollback,
restore timing, workload observations, destination controls and account
boundaries. Name the most consequential unresolved risk, what it could
cost the owner, and what evidence would change your recommendation.
If you choose a release later, apply the rehearsed procedure to that
decision. The learning exercise ends with your judgment.

## Review v1

Ask the reviewer for a fresh incident with a changed check cadence and one
missing observation. Without notes, go from the first symptom to evidence,
explanation and next action. Reopen your first prediction. Which earlier
assumption would you challenge immediately today? Which task can you now
perform with less help? Pick one remaining weak spot to practice again.
Finish with the [milestone review](README.md#finishing-a-milestone).

**Read when needed** · Compare your drawing with OWASP guidance on
[SSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
and [resource consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/).
Pick one control you can demonstrate and one assumption your drawing missed.
