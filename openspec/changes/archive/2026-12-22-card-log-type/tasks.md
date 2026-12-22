# Tasks

## 1. Log the kind

- [x] 1.1 Split the shell fallback in `target_kind` into `github`, `web request` and `other`; tests cover each
- [x] 1.2 Return the pending folder from `approval_cards.py status`; a test finds it in the output
- [x] 1.3 Read the pending record when a card is raised and log its kind, tool and folder with the session; tests cover a granted, a declined and an expired card, and a missing record
- [x] 1.4 Check that no log entry holds command text; a test approves a command with a marker string and does not find it in the log

## 2. Verify

- [x] 2.1 The full gate test suite and `openspec validate card-log-type --strict` pass
- [x] 2.2 Approve one harmless card on the live server; its log entry names the kind
  2026-12-22: the granted cards 99097c575f0f (Edit) and 06d3e2996fe8 (Bash) log `kind: write`, the tool, folder and session; no command text.

## Workflow follow-up

- After a week of entries, count them by kind, folder and session, and use that to set the scope of task-wide approvals.
