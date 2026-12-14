## MODIFIED Requirements

### Requirement: Gate messages use the instance's names
Every message a guard shows SHALL take the gate's name and the
orchestrator's name from the policy, which retinue fills from the
instance. Every message SHALL still carry the draft id in the form the
plugin reads.

#### Scenario: External write blocked after the move
- **WHEN** an external write is blocked in the operator's setup
- **THEN** the message names the gate's persona and carries the draft id

## ADDED Requirements

### Requirement: A block message names the channel that will answer
A block with a draft id SHALL tell the agent how the operator will answer.
When approval cards are on and the session can show one, it SHALL say the
operator answers on the card and the identical call is then retried, and it
SHALL NOT tell the agent to ask for a typed code. Where no card can be
shown, it SHALL give the typed `approve <id>` form.

#### Scenario: Card available
- **WHEN** an interactive root session with cards on is blocked
- **THEN** the message carries the draft id and says to wait for the card,
  with no request for a typed code

#### Scenario: No card possible
- **WHEN** a scheduled run or a child session is blocked, or cards are off
- **THEN** the message gives the typed `approve <id>` form, or for a
  delegated run the return-as-draft form

#### Scenario: Card expired
- **WHEN** a card goes unanswered for the approval lifetime
- **THEN** the error says the card expired and the operator may still approve
  it, and tells the agent to ask for a new card by retrying, not to relay a
  code
