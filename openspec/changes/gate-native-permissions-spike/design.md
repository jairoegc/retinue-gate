# Design

## Context

Current gate: Python guards run through an OpenCode plugin (Claude Code
hooks no longer used); approvals are draft ids bound to the exact call,
released by a typed `approve <id>` or a card. See `openspec/specs/safety-gate/spec.md`
and the OpenCode V2 permissions documentation.

## Goals / Non-Goals

**Goals:** a requirement-by-requirement decision table backed by tests in a
scratch config; a go / no-go on shrinking the gate; a list of external
projects to evaluate.

**Non-Goals:** changing the live gate; removing any guard; evaluating
external projects in depth (follow-up).

## Decisions

- The spike runs in a throwaway OpenCode config and a scratch repo, never the
  live gate checkout, because guards run live and a half-edit blocks every
  shell call.
- Output is `docs/native-permissions-decision.md` plus follow-up proposals.
- Evidence beats docs: each "native covers it" claim needs a run.

## Risks / Trade-offs

- OpenCode V2 permissions may change; pin the version tested (the gate already
  adopts a version only after it is proven live).
- Shell scanner is best effort; it may not replace the text guard. The spike
  must try `eval`, command substitution, heredocs and `bash -c` wrappers.
- Unattended `ask` behaviour is undocumented for delegated and scheduled runs.
