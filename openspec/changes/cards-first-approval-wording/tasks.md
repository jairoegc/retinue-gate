# Tasks

## 1. Gate repo

- [ ] 1.1 Add the shared "how it is answered" helper to `gate/common.py` (cards on + fence live + interactive root, else typed form)
- [ ] 1.2 Use it in `guard_external_writes.py` and `guard_write_grants.py`
- [ ] 1.3 Update gate tests for the new wording; add cases for card, no-card, delegated
- [ ] 1.4 Bump VERSION patch, tag, `bin/gate_pin.py set` in the engine, commit `gate.pin.json`

## 2. Engine repo

- [ ] 2.1 Update expiry and decline messages in `gate/opencode/approval_channel.ts` and its tests
- [ ] 2.2 Update the External writes section of `AGENTS.md` (engine) to card-first
- [ ] 2.3 Run suite, ruff, `make test-plugin`, and a smoke of each guard in a worktree

## 3. Instance

- [ ] 3.1 Reword `prompts/dev-task.txt` line 8 to card-first (typed form only if no card appears)
- [ ] 3.2 Update `cards/gate.md` Approvals section; regenerate policy and AGENTS.md
- [ ] 3.3 Spot-check: a dev task push shows a card and the agent does not ask for a code
