## ADDED Requirements

### Requirement: The card log says what kind of action was answered
Each card outcome SHALL be logged with the time, the draft id, the outcome, the
kind of action, the tool, the folder and the session. The log SHALL NOT hold the
command, the call's input or any content. A failure to read or write these
fields SHALL NOT change the decision.

#### Scenario: A granted push
- **WHEN** the operator approves a `git push` card
- **THEN** the log entry has the kind `git push`, the folder and the session,
  and not the command

#### Scenario: A web request
- **WHEN** the operator answers a card for a `curl` POST
- **THEN** the log entry has the kind `web request`

#### Scenario: No pending record
- **WHEN** the record for a card cannot be read
- **THEN** the outcome is logged without the kind, and the approval works as
  usual
