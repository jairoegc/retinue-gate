# Tasks

## 1. Inventory

- [x] 1.1 List every `safety-gate` requirement with a one-line duty and its current guard
- [x] 1.2 Pin the OpenCode version under test and note its permission docs revision

## 2. Scratch tests (throwaway config)

- [-] 2.1 Push, `gh pr`, `gh api` non-GET: native `ask` card and `deny`; compare with the guard's decisions
  - not run; recorded in the decision doc
- [x] 2.2 Shell scanner evasion set: `eval`, `$(...)`, heredoc, `bash -c`, aliased git; compare with the text guard
- [x] 2.3 Unattended `ask` in a delegated and a scheduled run: what happens, does it deny
- [-] 2.4 Saved "always" approval widening a later call
  - not run; recorded in the decision doc
- [x] 2.5 Missing or malformed rule file: fails open or closed
- [x] 2.6 Code Mode `execute` with nested MCP writes: does each nested tool ask
- [-] 2.7 Per-agent `edit` scope versus write grants
  - not run; recorded in the decision doc

## 3. Decision

- [x] 3.1 Write `docs/native-permissions-decision.md`: keep / move / retire per requirement, with evidence
  - orchestrator docs/native-permissions-decision.md.
- [x] 3.2 Draft follow-up change proposals for any "move" or "retire"
  - engine change headless-run-sandbox (archived 2026-12-14).
- [x] 3.3 Write the candidate list of open-source agents, plugins and tools to evaluate next, with what each might replace or improve
  - alternatives table in the decision doc (openmoat, box, avakill, agentjail).
