## ADDED Requirements

### Requirement: A granted call says it was approved
A call that ran because the operator granted its approval card SHALL end
its result with one line from the gate naming the draft id. A call that
failed, or ran without a card, SHALL get no such line.

#### Scenario: Granted and completed
- **WHEN** the operator grants a card and the call completes
- **THEN** its result ends with the gate's line naming the draft

#### Scenario: Granted but failed
- **WHEN** the operator grants a card and the call fails
- **THEN** the error is left as it is

#### Scenario: No card
- **WHEN** a call runs on a typed approve or was never blocked
- **THEN** its result has no such line
