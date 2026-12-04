## ADDED Requirements

### Requirement: The plugin's own tools are judged by name
Every tool the engine's OpenCode plugin registers SHALL be in the gate's
list of tools judged by name, so it is never gated as an unknown external
write. A test SHALL fail when the plugin exports a `retinue_*` tool name the
list lacks.

#### Scenario: A new plugin tool ships
- **WHEN** a change adds a `retinue_*` tool and forgets the list
- **THEN** the plugin test suite fails naming the tool

#### Scenario: A task transition on the server
- **WHEN** a session calls `retinue_task` or `retinue_knowledge`
- **THEN** the gate does not ask for an approval
