# Proposal

Tracker: EST-31. Step 4 of the option A sequence; needs EST-11 and EST-6.
The design is written after EST-6, whose spike checks cards under T3.

## Why

A gated call already raises a card in the harness. Behind it the gate still
keeps an older path: a draft id, a pending record, an approval marker and a
typed `approve <id>`. Two ways to approve mean twice the rules, and a card
that expires leaves a draft behind.

There are also many cards: 798 in the first half of December. Of all 872
recorded, 814 were granted. Cards that are almost always granted train the
operator to accept without reading. In the T1 spike the operator accepted two
by mistake.

Hiding secrets by access (EST-11) removes one reason to ask about harmless
commands.

## What Changes

- **In an interactive session the card is the only approval.** It covers
  external writes and writes outside the agent's folder and grants. A granted
  card releases that one call; a declined or expired one refuses it, and the
  agent has to ask again.
- **No draft in between:** no draft id, pending record or typed approval in
  sessions that can show a card.
- **Never on a card, always refused:** reading secrets, changing the
  harness's configuration, changing the gate's policy.
- **Where no card can appear** (delegated, scheduled and child runs), the
  call is refused and its text goes back to whoever asked. That session makes
  the call and gets the card.
- **The gate agent's review of each draft goes away.** The guards decide and
  the operator reads the card.
- **Fewer routine cards.** The card log has recorded the kind of action since
  2026-12-22. Two weeks of it show which kinds are routine, and the operator
  decides which stop asking. Nothing is allowed by assumption.

## What Does Not Change

- "Always allow" never answers a later card.
- Only the operator's front-end answers a card.
- Other harnesses with no card keep `gate approve` in a terminal.

## Capabilities

### Modified Capabilities
- `safety-gate`: cards replace drafts in interactive sessions; no review by
  the gate agent.

## Impact

- The gate's guards, OpenCode plugin and approval store; the engine's block
  messages and instructions that mention `approve <id>`.
- The pending records feed the doctor and the pets. Both have to read the
  open cards instead.

## OpenCode 2.6.7 (measured in EST-29)

Each Code Mode call now has its own call id in plugin hooks, the hooks say
whether a script made the call, and `execute.before` can reject with
`Tool.Error`. Also add `opencode.session.rename` to the allowed calls: the
name now has three parts and asks for a card.
