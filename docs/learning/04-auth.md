# 4 · Who can do what?

[Learning plan](README.md) · [Account rules](../spec.md#account-deletion-and-restoration)

**Skill** · Explain how the application recognizes someone, what they're
allowed to do, and when that permission ends.

## First sitting

Give Alice two monitored sites and Bob one. Use disposable accounts.
Pick one action from your API. Predict what Alice, Bob and a signed-out
visitor should see when they ask about Alice's site. For each prediction,
say what should happen in storage and whether any background work should
follow. Keep one allowed action in the comparison. What would “deny everyone”
look like?

## Build on it

1. **Signup and login.** Explain the journey from an entered email and
   password to the correct account. Revisit two users choosing the same
   password. What does your Argon2id library need at registration and
   verification? Which information belongs in neither a response nor a
   log? Use invented credentials throughout.
2. **Identity over time.** After a successful login, how does a later
   request establish who it's from? Compare two approaches you could
   explain and maintain. What expires, what can be revoked, and what
   happens if Alice signs out on only one device?
3. **Ownership.** Follow one read and one change through the real API,
   including history and notification settings. Where is the decision
   made? If a client never renders a button, what does that demonstrate
   about permission to perform the action?
4. **Deletion and restoration.** Remove one of Alice's sites, leave another
   active, then delete her account while she's signed in. Ask about an
   existing session, a new signup with differently cased email and
   restoration. Observe Bob's account throughout. Who is authorized to
   request and approve restoration?

## Show the reviewer

Predict the visible response and any stored changes for a request chosen
by the reviewer. Compare them with what actually happened. Point to where
identity, ownership and account activity were each established. Explain
which of those questions a background worker will need to ask again.

**Stretch on paper** · Alice loses access after a check was requested
but before it starts. Who could still experience a side effect? Keep the
answer for the next two milestones.

**Read when needed** · Use OWASP's [authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
and [session lifecycle guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
to challenge a specific assumption in your own drawing.
