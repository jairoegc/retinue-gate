# Proposal

## Why

Approval cards work (409 granted in the card log) but agents still ask the
operator for `approve <id>` codes. Three texts teach it: the guards' block
message, the card-expiry message, and the instructions agents load (dev-task
prompt, engine AGENTS.md). The operator prefers cards and finds the codes
confusing.

## What Changes

- The external-write and write-grant block messages are card-first when
  approval cards are on and the session can show one: they name the draft id
  (the plugin reads it) and tell the agent the operator answers on the card
  and the identical call is then retried. They do not tell the agent to ask
  for a typed code.
- Where no card can appear (delegated, scheduled, child session, fence open,
  cards off) the message keeps the typed `approve <id>` form, or the "return
  this as a draft" form for delegated runs.
- When a card is offered and not answered (expired) or the offer is refused,
  the error given to the agent says the card is still the way, with the typed
  form as a stated fallback only.
- Instructions outside this repo follow: the engine AGENTS.md External writes
  section and the instance's `prompts/dev-task.txt` (tracked as tasks, edited
  in their own repos).
- **BREAKING (messages only):** the byte-identical-message promise of
  "Gate messages use the instance's names" is narrowed to names, not wording.

## Capabilities

### New Capabilities

### Modified Capabilities
- `safety-gate`: block messages state the channel that will answer; the
  names requirement no longer freezes the wording.

## Impact

`gate/guard_external_writes.py`, `gate/guard_write_grants.py`,
`gate/common.py` (shared message helper), the plugin's expiry and decline
messages in the engine's `gate/opencode/approval_channel.ts`, tests, VERSION
patch bump and engine pin; engine AGENTS.md and the orchestrator's
`prompts/dev-task.txt`.
