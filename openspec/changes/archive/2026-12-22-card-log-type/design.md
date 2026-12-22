# Design

## Context

The guard already writes a pending record for each draft with the tool, the
target kind, the folder and the time. The plugin raises the card and writes the
log, but knows only the draft id and the call.

## Goals / Non-Goals

**Goals:** count approvals by kind, folder and session.

**Non-Goals:** grouping approvals; a report command; recording any content.

## Decisions

- **The plugin reads the pending record when it raises the card.** Approving
  removes the record, so reading it later would be too late. Working out the
  kind again in the plugin was rejected, since the two versions would drift.
- **A missing or unreadable record logs the old fields only.** The log never
  affects the decision.
- **`approval_cards.py status` also returns the pending folder**, as it already
  does for the log, so the path stays in one place.

## Risks / Trade-offs

- [Folder names can name a client or project] → the log stays in the gate's
  private state folder, where the pending records already hold them.
