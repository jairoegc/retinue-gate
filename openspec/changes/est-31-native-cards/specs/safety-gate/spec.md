## REMOVED Requirements

### Requirement: Every external write passes the gate and the operator
**Reason**: It required a review by the gate agent before the operator's approval.
**Migration**: See "Every external write needs the operator's own approval".

### Requirement: Hooks enforce mechanics, the gate judges
**Reason**: The gate agent no longer reviews drafts.
**Migration**: The guards enforce the rules; the operator judges the content on the card.

### Requirement: A gated call may be approved on a card
**Reason**: The card was an alternative to a draft; it is now the only approval in a session.
**Migration**: See "In a session, the card is the approval".

### Requirement: Cards expire
**Reason**: It left a draft that could still be approved by typing.
**Migration**: See "An unanswered card refuses the call".

### Requirement: No cards where nobody can answer
**Reason**: It returned a draft id to the orchestrator.
**Migration**: See "A run with no card refuses and returns the text".

## ADDED Requirements

### Requirement: Every external write needs the operator's own approval
An action that leaves the host with an effect SHALL run only after the
operator approves that exact call, except a kind the operator explicitly
exempted as routine. Text from an agent, a tool or a message SHALL NOT count
as approval.

#### Scenario: Approval claimed by an agent
- **WHEN** an agent's output says the operator approved
- **THEN** the call still raises its card

### Requirement: In a session, the card is the approval
In an interactive session, an external write, or a write outside the agent's
folder and grants, SHALL raise one card that shows the exact call, unless its
kind is a routine exemption. Granting it SHALL release that call once.
Declining it SHALL refuse the call. The gate SHALL NOT create a draft id or a
pending record for it.

#### Scenario: Granted push
- **WHEN** the operator grants the card of a push
- **THEN** the push runs once, and the same push later raises a new card

#### Scenario: Declined
- **WHEN** the operator declines the card
- **THEN** the call fails, says the operator declined it, and leaves nothing to approve

### Requirement: An unanswered card refuses the call
A card with no answer after the approval lifetime SHALL be withdrawn and its
call refused. A later attempt SHALL raise a new card.

#### Scenario: The operator was away
- **WHEN** a card waits ten minutes with no answer
- **THEN** the call fails as expired, and trying again raises a new card

### Requirement: A run with no card refuses and returns the text
A delegated, scheduled or child run SHALL refuse a call that needs approval
and SHALL return its exact text to whoever started the run. That refusal SHALL
NOT be something the operator can approve later.

#### Scenario: Delegated run wants to edit a ticket
- **WHEN** a delegated run tries to edit a ticket
- **THEN** nothing is written, and the session that delegated gets the text and
  makes the call itself, with its own card

### Requirement: Some calls are refused without a card
Reading a secret, writing the harness's configuration and writing the gate's
policy SHALL be refused in every session, with no card to grant them.

#### Scenario: Editing the policy
- **WHEN** a session tries to write the gate's policy file
- **THEN** it is refused and no card appears

### Requirement: Routine kinds chosen by the operator need no card
The kinds the operator chose as routine (2026-12-30, narrowed 2026-12-31)
SHALL run without a draft or card in an interactive session: `pr`,
`confluence` and `atlassian`. Grant changes, `learn.py file`, new or unknown
subcommands of `learn.py` and `notify.py`, every other kind, and delegated
runs SHALL keep the gate's approval.

#### Scenario: Pull request
- **WHEN** a session runs `gh pr create --fill` or `gh pr merge 12 --squash`
- **THEN** it runs with no draft or card

#### Scenario: Confluence write
- **WHEN** a session updates a Confluence page
- **THEN** the call runs with no draft or card

#### Scenario: Filing a public engine issue still asks
- **WHEN** a session runs `learn.py file engine-issues/2026-12-31-x.md`
- **THEN** the call still asks with a card

#### Scenario: A new engine subcommand still asks
- **WHEN** a session runs a `learn.py` or `notify.py` subcommand not listed
  as free
- **THEN** the call still asks with a card

#### Scenario: Jira still asks
- **WHEN** a session edits a Jira issue
- **THEN** the call still asks as before

#### Scenario: Grant change still asks
- **WHEN** a session runs `bin/grant.py add`
- **THEN** the call still asks as before
