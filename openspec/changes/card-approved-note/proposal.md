# Proposal

## Why

When the operator approves a call on its card, the call simply runs. The
model sees the same result as for a call the gate never stopped. On
2026-12-21 an orchestrator tested the gate after a restart, the operator
granted the cards, and the orchestrator concluded the gate was not live.

## What Changes

- A call that ran because its card was granted ends its result with one
  text line from the gate: the operator approved it on its card, with the
  draft id.
- A call that failed after a grant, or ran without a card (typed approve,
  no block), gets no line.

No approval rule changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `safety-gate`: what a granted call's result says.

## Impact

`gate/opencode/gate.ts` (the `execute.after` hook), `plugin.ts`. Relies on
OpenCode 2.2.7 letting an `execute.after` hook replace `result.content`, as
its own tool-input repair plugin does.
