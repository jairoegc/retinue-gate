# Design

## Context

The guards (Python) run first and build the block message; the OpenCode
plugin then parses `draft id <12 hex>` from it and raises the card. A granted
card hides the message from the agent. The agent sees the message only when
no card is raised or the card ends unanswered. The policy already carries
`approval_cards`, and the guards already know `delegated(loaded)`.

## Goals / Non-Goals

**Goals:** agents never ask for a code when a card will appear; the typed
form stays as the fallback; one shared message builder.

**Non-Goals:** removing typed approval; changing who may approve; the wider
question of native OpenCode permissions (see gate-native-permissions-spike).

## Decisions

- One helper in `common.py` builds the "how it is answered" sentence from
  policy (`approval_cards`) and the session kind; both guards call it.
  Alternative: let the plugin rewrite the message after a failed offer. Kept
  as the fallback path only, because the guards also run in non-plugin
  contexts and the agent must never see a wrong instruction first.
- The draft-id token stays byte-compatible with `DRAFT_IN_REASON`.
- The expiry and decline messages in the plugin change in the engine repo.

## Risks / Trade-offs

- Policy says cards are on but the fence is open: no card appears and the
  agent was told to wait. Mitigation: the helper reads the same switch and
  fence status as `approval_cards.py status`; on a gap it prints the typed form.
- Tests asserting the old wording need updating; message text in the engine
  suite pins it.
