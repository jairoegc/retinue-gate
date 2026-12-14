# Proposal

## Why

OpenCode V2 now ships rule-based permissions (allow / deny / ask per action
and resource, once/always/reject cards, per-agent rules, nested-tool
enforcement under Code Mode, hard-deny policies). The gate was built before
that and re-implements part of it, including the large Code Mode canonical
form machinery. The operator no longer uses Claude Code harness hooks. We
need evidence on what the gate still uniquely does before deciding to shrink
it.

## What Changes

- A read-only spike: map every `safety-gate` requirement to keep, move to
  native rules, or retire, with evidence from a throwaway OpenCode config.
- Test the known risk points: shell scanner failure cases, unattended `ask`,
  plugin veto and fail-closed behaviour, saved "always" rules widening an
  approval, Code Mode nested-tool prompts.
- Produce a decision document and, if warranted, follow-up change proposals.
  No gate behaviour changes here.
- Record a short list of open-source agents, plugins and tools to evaluate
  next as replacements or improvements.

## Capabilities

### New Capabilities
- `gate-native-permissions`: the record of which gate duties native OpenCode
  permissions cover, with the conditions under which the gate may rely on them.

### Modified Capabilities

## Impact

New spec and a decision document only. Later changes may touch the engine's
OpenCode plugin, the instance's `opencode.jsonc` and the gate's guards.
