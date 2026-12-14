# gate-native-permissions Specification

## Purpose
Records which duties of the gate native OpenCode permissions cover, so the gate relies on native rules only where the evidence supports it.

## Requirements

### Requirement: Every gate duty has a recorded owner
Each requirement of `safety-gate` SHALL be recorded as kept in the gate,
moved to native rules, or retired, with the evidence for that call.

#### Scenario: A requirement is reviewed
- **WHEN** the spike reviews a gate requirement
- **THEN** the decision document names its outcome and the test or doc that
  supports it

### Requirement: Native reliance needs a fail-closed test
The gate SHALL rely on a native rule for a duty only if a test shows the
duty still holds when the rule file is missing, malformed or overridden by a
saved "always" approval.

#### Scenario: Rules fail to load
- **WHEN** the native rule file is missing or invalid in a test run
- **THEN** the guarded call is refused, not allowed

#### Scenario: Saved approval
- **WHEN** a test grants "always" on a push card and then attempts another push
- **THEN** the second push still asks, or the duty stays in the gate

### Requirement: Unique duties are named
Duties no native feature covers (provider content classification, state-file
owners, mailbox and summon limits, front-end credential fence) SHALL be
listed as kept, with the reason.

#### Scenario: Classification before a provider
- **WHEN** the spike reviews content classification
- **THEN** it is recorded as kept because no native permission sees task
  content or provider choice
