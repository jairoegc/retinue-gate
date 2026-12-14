# Tasks

## 1. Gate repo

- [x] 1.1 Add the shared "how it is answered" helper to `gate/common.py` (cards on + fence live + interactive root, else typed form)
- [x] 1.2 Use it in `guard_external_writes.py` and `guard_write_grants.py`
- [x] 1.3 Update gate tests for the new wording; add cases for card, no-card, delegated
- [x] 1.4 Bump VERSION patch, tag, `bin/gate_pin.py set` in the engine, commit `gate.pin.json`
  - v0.3.1 (5ab8688), engine pin b0e4203.

## 2. Engine repo

- [x] 2.1 Update expiry and decline messages in `gate/opencode/approval_channel.ts` and its tests
- [x] 2.2 Update the External writes section of `AGENTS.md` (engine) to card-first
- [x] 2.3 Run suite, ruff, `make test-plugin`, and a smoke of each guard in a worktree

## 3. Instance

- [x] 3.1 Reword `prompts/dev-task.txt` line 8 to card-first (typed form only if no card appears)
- [x] 3.2 Update `cards/gate.md` Approvals section; regenerate policy and AGENTS.md
  - instance a1640c9.
- [x] 3.3 Spot-check: a dev task push shows a card and the agent does not ask for a code
  - approval-cards log: three dev-repo git pushes on 2026-12-09 (integrations-kabam2mqtt, integrations-kabam-patches) answered on cards, granted.
