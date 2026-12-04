# tool-gate Specification

## Purpose
A standalone approval gate for coding agents: one core that judges tool
calls from any harness with a pre-tool hook, against a policy file it
owns, with approvals only the operator can give.

## Requirements

### Requirement: One event protocol for every harness
The gate's core SHALL take one tool event as JSON (harness, session,
working folder, tool name, tool input) and return one decision: `allow`,
`deny` with a reason, or `ask` with a reason and a draft id. Every adapter
SHALL translate its harness's event into this shape and the decision back,
and the same call SHALL reach the same decision from any harness.

#### Scenario: Same push from two harnesses
- **WHEN** Claude Code and OpenCode each run `git push origin dev` in the
  same folder under the same policy
- **THEN** both get `ask` with the same draft id

### Requirement: The policy file
The guards SHALL read only the policy file (`gate.json`, default
`~/.config/<gate>/gate.json`, overridable by one env var) and the gate's
own state. The policy SHALL hold agents by folder with their write scope
and grants, protected paths, state files with their owners, gated scripts
with free subcommands, the delegated-run marker, and display names. The
guards SHALL NOT import retinue code or read a retinue instance.

#### Scenario: No retinue installed
- **WHEN** a user installs only the gate, writes a policy with one agent
  folder, and runs Claude Code there
- **THEN** writes outside the folder and `git push` are asked for, and
  secret paths are denied

#### Scenario: Unknown policy key
- **WHEN** `gate.json` holds a key the gate does not know
- **THEN** every guard that needs the policy denies, naming the key

### Requirement: The gate fails closed without a policy
With the policy missing or unreadable, the secrets guard SHALL run with
its built-in protected paths, every external write and every write
outside the session's working folder SHALL be asked for, and no approval
SHALL be recorded. A guard that errors or times out SHALL deny. The
secrets guard SHALL never fail because of the policy: it uses it only for
its display name and extra protected paths.

#### Scenario: Policy missing
- **WHEN** no policy file exists and an agent calls a mail send tool
- **THEN** the call is denied, naming the missing policy

#### Scenario: Policy missing, guards fall back
- **WHEN** the policy is missing
- **THEN** the secrets guard runs with its built-in paths, an MCP external
  write is denied, no approval is recorded, and the state-owner guard
  allows, because no state files are declared

#### Scenario: Corrupt policy
- **WHEN** the policy file doesn't parse and an agent writes a file
- **THEN** the write is denied, while reads and secret checks work as
  usual

#### Scenario: Policy missing, approval typed
- **WHEN** the policy is missing and the operator types `approve <id>`
- **THEN** no approval is recorded

### Requirement: Approvals only from the operator
An approval SHALL be recorded only by (a) a user-prompt hook, on the
operator's literal `approve <id>`, in a harness whose hook fires only on
typed prompts and outside a delegated run, or (b) `gate approve <id>` run
in a terminal that is not a tool call of any gated session. An approval
SHALL be one-use, bound to the exact call, and expire after ten minutes.
The approvals folder SHALL be unreachable to every gated tool call.

#### Scenario: Terminal approval
- **WHEN** a harness has no user-prompt hook, a push is asked for with id
  `abc123`, and the operator runs `gate approve abc123` in a plain shell
- **THEN** the identical retry passes once

#### Scenario: Agent runs the approve command
- **WHEN** a gated session's shell tool runs `gate approve abc123`
- **THEN** the call is denied and no approval is recorded

### Requirement: Adapters only where a pre-tool hook exists
The gate SHALL ship an adapter only for a harness verified to run a hook
before every tool call and to honour its deny. Each adapter SHALL carry a
probe that must be denied, and the gate's status command SHALL report a
harness as gated only after its probe was denied on the installed version.
A harness without such a hook SHALL be reported as ungated.

#### Scenario: Probe passes through
- **WHEN** a harness update stops honouring the hook and the probe call
  is not denied
- **THEN** status reports that harness as ungated, naming the version

### Requirement: Limits are stated
The gate's README and status output SHALL state that it guards tool calls
and is not a sandbox: shell rules parse the literal command text, so a
command built or run indirectly (`eval`, `sh -c` / `bash -c`, a variable
in the program word, text piped into a shell, a script) is not caught, and
indirect routes a guard cannot see are out of its reach. For the calls it
does catch, the operator's approval is the control.

#### Scenario: Indirect shell text
- **WHEN** a shell call runs a push indirectly, e.g. `X=push; git $X`,
  `bash -c "git push"` or `eval` of encoded text
- **THEN** the shell rules do not catch it, and the README and status
  output say so
