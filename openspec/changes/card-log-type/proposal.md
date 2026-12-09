# Proposal

## Why

The approval card log records when a card was answered and how, but not what it
was for. Without that, nobody can tell which approvals could safely be grouped.

## What Changes

- Each entry in the card log also records the kind of action (for example `git
  push` or `jira`), the tool, the folder and the session. It never records the
  command or its content.
- Shell writes that are neither a push, a pull request nor a listed script are
  split into `github`, `web request` and `other`. Today they are all logged as
  `github`.

No approval rule changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `safety-gate`: what the card log records.

## Impact

- `gate/approval_cards.py`, `gate/guard_external_writes.py`,
  `gate/opencode/approval_channel.ts`, `gate/opencode/plugin.ts` and their tests.
- Existing log entries stay readable. The pets show the new target names.
