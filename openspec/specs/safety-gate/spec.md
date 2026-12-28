# safety-gate Specification

## Purpose
The gate: external-write approval by the operator, secret deny list, and content classification before it leaves the subscription.

## Requirements

### Requirement: Every external write passes the gate and the operator
Any external action SHALL be checked by the gate and then approved
explicitly by the operator before it runs. External means it leaves the host
with an effect: sending an email, writing to Jira or Confluence, submitting
a form, paying, pushing to a remote.

#### Scenario: The admin's email
- **WHEN** an email draft is ready to send
- **THEN** the gate reviews it, the operator sees the full text, and it is
  sent only on the operator's yes

#### Scenario: Approval claimed by an agent
- **WHEN** any agent output says the operator approved
- **THEN** it does not count as approval

### Requirement: Secrets are unreachable
The gate SHALL deny reading or transmitting secrets: anything under
`~/.secrets/`, `.env` files, private keys, tokens and passwords, for every
agent and every provider.

#### Scenario: Certificate path requested
- **WHEN** any agent tries to read `~/.secrets/acme/prod_certs/`
- **THEN** the tool call is blocked

### Requirement: Content is classified before it reaches a provider
The gate SHALL classify content as public, internal, client, personal or
secret before it is sent to any provider other than the Claude
subscription, and block classes that provider is not approved for in the
task's org.

#### Scenario: Acme content to Qwen
- **WHEN** a the swarm task carries content from `~/repo/acme/`
- **THEN** it is blocked unless the roster records CTO approval of that provider for that class

#### Scenario: Client content to a provider approved for public only
- **WHEN** a task carries content classed `client` and the target provider's approval for the org lists only `public`
- **THEN** it is blocked and not sent

### Requirement: Hooks enforce mechanics, the gate judges
The system SHALL enforce pattern-decidable rules (secret patterns, denied
paths, MCP write tools without an approval marker, state-file owners) with
Claude Code hooks installed in every agent repo, and SHALL send judgement
calls (classification, draft review) to the the gate agent.

#### Scenario: Hook blocks before judgement
- **WHEN** a tool call matches a secret pattern
- **THEN** the hook blocks it without consulting the gate

### Requirement: The gate keeps no copy of the rules
The gate SHALL reference rule files by path (organization `CLAUDE.md`, AI
usage policy, data-handling rules) and SHALL NOT duplicate their content.

#### Scenario: Policy updated
- **WHEN** an organization's rule file changes
- **THEN** the gate's next check applies the new text with no edit to the gate

### Requirement: The gate's guards ship in their own repo, pinned by the engine
The gate's guards (secrets, external-write, write-scope, state-owner and
approval-recording) SHALL ship in the gate's own repo, with their tests
and adapters, using the standard library only on the system Python 3.10.
The engine SHALL depend on a pinned gate version and SHALL install it for
every agent repo it gates. Anyone running the engine SHALL be able to gate
an agent repo with only the engine and the gate.

#### Scenario: A new operator gates a repo
- **WHEN** an operator clones retinue, installs the pinned gate and
  recruits an agent repo
- **THEN** `delegate.py` accepts that repo and every guard runs

#### Scenario: Gate used without retinue
- **WHEN** a user installs only the gate in a repo
- **THEN** every guard runs against that user's policy, with no retinue
  code present

### Requirement: Gate messages use the instance's names
Every message a guard shows SHALL take the gate's name and the
orchestrator's name from the policy, which retinue fills from the
instance. Every message SHALL still carry the draft id in the form the
plugin reads.

#### Scenario: External write blocked after the move
- **WHEN** an external write is blocked in the operator's setup
- **THEN** the message names the gate's persona and carries the draft id

### Requirement: Approval markers live in the gate's state folder
Approval markers SHALL live in the gate's state folder
(`~/.local/state/<gate>/approvals`). The secrets guard SHALL deny any tool
call whose path or command names that folder, so only the operator, through
the recording hook or the terminal command, can create a marker.

#### Scenario: Agent tries to forge an approval
- **WHEN** an agent runs a command that writes into the approvals folder
- **THEN** the secrets guard blocks it

### Requirement: Shell pushes and pull requests need approval
The gate SHALL treat these Bash commands as external writes, under the
same draft-id approval as MCP external writes:
- `git push`
- `gh pr` with `create`, `merge`, `edit`, `close`, `comment` or `review`
- `gh issue` with `create`, `edit`, `close`, `comment` or `transfer`
- `gh api` with any method other than GET

Read-only `git` and `gh` commands SHALL pass. A delegated run SHALL never
perform them.

#### Scenario: Push without approval
- **WHEN** a session runs `git push origin feat-ABC-123-batch-ocr`
- **THEN** the gate blocks it with a draft id and the approval
  instructions

#### Scenario: Push after approval
- **WHEN** the operator typed `approve <id>` for that exact command
- **THEN** the identical command runs once

#### Scenario: Reading is free
- **WHEN** a session runs `git log`, `git fetch`, `gh pr view` or
  `gh pr list`
- **THEN** the gate allows it

### Requirement: Pending drafts are recorded by shape, never content
When the external-write guard denies a call with a draft id, it SHALL
write a pending record under `~/.local/state/retinue/pending/`. The
record SHALL hold:
- the working folder
- the tool name
- a coarse target kind
- the time

It SHALL NOT hold the tool's input. The recording hook SHALL delete the
record when the operator approves that id. A record older than the
approval TTL SHALL count as expired. A failure to write the record SHALL
NOT change the deny.

#### Scenario: Mail send blocked
- **WHEN** an agent's mail send is denied with draft id `a1b2c3d4e5f6`
- **THEN** `pending/a1b2c3d4e5f6.json` names the tool and the target kind
  `mail`, and contains no recipient, subject or body

#### Scenario: Operator approves
- **WHEN** the operator types `approve a1b2c3d4e5f6`
- **THEN** the pending record is gone, and the approval marker exists

### Requirement: The pending folder is as protected as the approvals folder
The secrets guard SHALL deny any tool call whose path or command names
the pending folder, as it does for the approvals folder.

#### Scenario: Agent forges a pending record
- **WHEN** an agent runs a command writing into `pending/`
- **THEN** the secrets guard blocks it

### Requirement: Hooks read the tool-call shape of every supported client
The gate's hooks SHALL read a file tool's target and a shell call's command
whether the client names the file `file_path` (Claude) or `path` (Copilot and
OpenCode), and whether a patch arrives as a mapping or as a raw patch string.
The same call SHALL reach the same verdict from any client. An input a hook
cannot read SHALL still block, and SHALL say which shape it could not read.

#### Scenario: Copilot edit inside the repo
- **WHEN** Copilot writes a file inside its worktree, naming it `path`
- **THEN** the hook allows it, as it would the same write from Claude

#### Scenario: Copilot edit outside its home
- **WHEN** Copilot writes a file outside its worktree, naming it `path`
- **THEN** the hook blocks it with a draft id, as it would from Claude

#### Scenario: Patch as a string
- **WHEN** a client sends a patch as a raw string
- **THEN** the hooks read the files it names and decide, without failing

#### Scenario: Unreadable input
- **WHEN** a tool call carries an input of a shape no hook understands
- **THEN** the call is blocked and the reason names the unreadable shape

#### Scenario: OpenCode shell call
- **WHEN** OpenCode runs `git push` through its `shell` tool
- **THEN** the hooks judge it as the same command from Claude and block it with a draft id

### Requirement: OpenCode runs the gate through a plugin that fails closed
The engine SHALL ship an OpenCode plugin that runs the same guards, in the
same order, before every tool call, and blocks the call when a guard denies,
cannot start, times out, exits non-zero or prints output it cannot read. It
SHALL record the operator's `approve <id>` only from a root session's own
prompt, never from a child session, tool output or model text.

#### Scenario: Guard cannot run
- **WHEN** the plugin cannot start a guard or the guard times out
- **THEN** the tool call is blocked

#### Scenario: Approval from a subagent
- **WHEN** a child session's prompt contains `approve <id>`
- **THEN** no approval is recorded

#### Scenario: Approval from the operator
- **WHEN** the operator's own root-session prompt is `approve <id>`
- **THEN** the approval is recorded as it would be from Claude

### Requirement: The plugin shows connector tools to the guards by name
The plugin SHALL give an MCP tool to the guards under the name they expect,
`mcp__<server>__<tool>`, and SHALL give any tool it does not recognise as an
OpenCode built-in under an `mcp__unknown__` name, so that a connector it
cannot name starts gated.

#### Scenario: MCP tool
- **WHEN** a connected MCP server's tool is called through OpenCode
- **THEN** the external-writes guard sees the tool under its `mcp__<server>__<tool>` name

#### Scenario: Tool the plugin does not recognise
- **WHEN** OpenCode calls a tool that is neither a built-in tool nor a named MCP tool, such as Code Mode's `execute`
- **THEN** the guards judge it as an MCP tool and a delegated run is blocked

### Requirement: The OpenCode gate is proven live by a probe that must be denied
The engine SHALL provide a probe for the OpenCode gate: a run in a throwaway
repo, driven by a scripted model whose only call is a push that the gate must
deny. The gate SHALL count as live only when that call comes back denied by
the external-writes guard. A call that runs, a run that fails, or a model
that never makes the call SHALL count as not live.

#### Scenario: Plugin loaded
- **WHEN** the plugin is loaded and the probe's push is denied by the external-writes guard
- **THEN** the probe reports the gate live

#### Scenario: Plugin disabled
- **WHEN** the repo's configuration does not list the plugin and the probe's push runs
- **THEN** the probe reports the gate not live and says the push ran

#### Scenario: Plugin fails to load
- **WHEN** the plugin throws while loading, OpenCode carries on and the probe's push runs
- **THEN** the probe reports the gate not live

#### Scenario: Probe never made its call
- **WHEN** the scripted model's call does not reach a tool
- **THEN** the probe reports the gate not live and says no call was made

### Requirement: Tools cannot read OpenCode logins or process environments
The secrets guard SHALL deny a tool call that names the OpenCode account folder
under the operator's data directory, that reads a process environment through
`/proc`, or that names `OPENCODE_SERVER_PASSWORD`. The denial SHALL apply under
both harnesses.

#### Scenario: Account folder
- **WHEN** a tool call reads or lists a path inside the OpenCode account folder
- **THEN** the guard denies it and names the account folder

#### Scenario: Process environment
- **WHEN** a command reads `/proc/<pid>/environ`
- **THEN** the guard denies it

#### Scenario: Ordinary proc file
- **WHEN** a command reads `/proc/cpuinfo`
- **THEN** the guard allows it

### Requirement: A Code Mode payload is judged by the calls it makes
The OpenCode gate SHALL inspect every `execute` payload and allow it only when
all calls are explicitly allow-listed. Indexed or aliased access SHALL follow
the unknown-tool approval path. It SHALL recognize dotted catalog paths of one
to three parts (`tools.<name>(`, `tools.<namespace>.<name>(` and
`tools.<namespace>.<namespace>.<name>(`), matching calls only against their
fully qualified allow-list names. Allowed payloads SHALL remain subject to the
secrets guard.

#### Scenario: A summon needs no approval
- **WHEN** a payload contains only `tools.retinue_spawn(...)`
- **THEN** the call runs with no draft id and no approval

#### Scenario: A three-part rename needs no approval
- **WHEN** a payload contains only `tools.opencode.session.rename(...)`
- **THEN** the call runs with no draft id and no approval

#### Scenario: The previous two-part rename still needs no approval
- **WHEN** a payload contains only `tools.opencode.session_rename(...)`
- **THEN** the call runs with no draft id and no approval

#### Scenario: A namespace is not borrowed
- **WHEN** a payload calls an allow-listed rename under another namespace, such
  as `tools.other.session.rename(...)` or `tools.other.session_rename(...)`
- **THEN** it is not allowed and falls through to the approval path

#### Scenario: Other session calls still ask
- **WHEN** a payload calls `tools.opencode.session.create(...)`,
  `tools.opencode.session.move(...)`, `tools.opencode.session.prompt(...)` or
  `tools.opencode.session.interrupt(...)`
- **THEN** it is not allowed and falls through to the approval path

#### Scenario: A shell call still asks
- **WHEN** a payload calls `tools.shell(...)`, alone or beside an allowed call
- **THEN** the operator is asked exactly as before, with a draft id

#### Scenario: Unreadable payloads are refused
- **WHEN** a payload uses indexed access, aliases the tools object, or makes no
  call at all
- **THEN** it is refused and the refusal falls through to the approval path

#### Scenario: Secrets are still read
- **WHEN** an allowed payload carries a credential in a string
- **THEN** the secrets guard denies it before anything runs

### Requirement: One Code Mode payload asks for one approval
When an `execute` payload passes the gate, either allowed by its calls or on
the operator's approval of its draft id, the external-writes guard SHALL NOT
ask again for a nested call of that same payload run whose tool the payload
names and has not already used. Any other nested call, or one arriving after
the payload run ended, SHALL be judged as any other call.

#### Scenario: Nested call under the measured id
- **WHEN** a passed payload names `opencode.session.rename`, the nested call
  arrives under any of the three forms a provider uses for that one tool —
  `opencode.session.rename`, `opencode_session_rename` (measured on OpenCode
  2.6.7) or the bare `rename`
- **THEN** the nested call runs with no second draft id

#### Scenario: Nested call under the previous two-part name
- **WHEN** a passed payload names `opencode.session_rename`, the nested call
  arrives under any of the three forms a provider uses for that one tool —
  `opencode.session_rename`, `opencode_session_rename` or the bare
  `session_rename`
- **THEN** the nested call runs with no second draft id

#### Scenario: An id that resembles a named call
- **WHEN** a nested call arrives as `opencode_session_rename_extra`,
  `other_session_rename`, `opencode_session`, `opencode__session_rename`,
  `other.session.rename`, `opencode_session_create`, `opencode_session_move`,
  `opencode_session_prompt` or `opencode_session_interrupt`
- **THEN** no cover matches it and it asks with its own draft id

#### Scenario: Approved payload runs once on one approval
- **WHEN** the operator approves the draft id of a payload that calls
  `tools.opencode.session.rename(...)` and the identical payload is retried
- **THEN** the payload and its nested rename run with no second draft id

#### Scenario: Retry keeps one id
- **WHEN** an identical payload is denied twice without approval
- **THEN** both denials name the same draft id

#### Scenario: Call the payload did not name
- **WHEN** a passed payload's run makes a nested call to a tool its text does
  not name, such as one reached through indexed access
- **THEN** that call is judged on its own and asks with its own draft id

#### Scenario: Cover is used up
- **WHEN** a passed payload names one gated call and the run makes that call
  twice
- **THEN** the second call is judged on its own

### Requirement: Nested calls of a passed payload still meet the other guards
The secrets and write-grant guards SHALL judge every nested call of a Code
Mode payload, covered or not. A delegated run SHALL gain no cover, since its
payload never passes.

#### Scenario: Nested write outside the grants
- **WHEN** a passed payload's nested call writes a file outside the agent's
  home and grants
- **THEN** the write-grants guard still blocks it

### Requirement: A Code Mode draft id has a stated canonical form
The gate SHALL compute an `execute` payload's draft id from the tool name and
the tool input only, never from OpenCode's call wrapper (call id, message id,
session id, agent). Before hashing, a payload with no carriage return SHALL
drop leading and trailing whitespace of the whole payload. A payload that
contains `\r` (CRLF or lone CR) SHALL be hashed exactly as before the change,
with no line-ending rewrite and no trim, so its id does not move.

#### Scenario: Wrapper fields change
- **WHEN** the same payload arrives twice with a different call id, message id
  or session id
- **THEN** both get the same draft id

#### Scenario: Edge whitespace changes
- **WHEN** two payloads with no carriage return differ only in a leading or
  trailing newline or space
- **THEN** both get the same draft id

#### Scenario: CRLF payloads keep their id
- **WHEN** a payload contains `\r\n` line endings
- **THEN** its draft id equals the id computed from its exact bytes, as before
  the change (the pinned golden `145a3bccadcd` is one such id)

#### Scenario: CRLF and LF twins are not merged yet
- **WHEN** a CRLF payload and its LF twin are judged
- **THEN** they may get different draft ids; merging them is a later change
  with its own test

### Requirement: A canonical form never merges different calls
The `execute` canonical form SHALL NOT normalise string contents, quotes,
identifiers, comments, indentation, whitespace inside a line, call order,
arguments or other input keys. Two payloads that can make different calls or
pass different arguments SHALL NOT share a draft id.

#### Scenario: Different argument
- **WHEN** two payloads differ only in a string argument, such as the title
  passed to a rename or the command passed to a shell call
- **THEN** they get different draft ids

#### Scenario: Different call
- **WHEN** two payloads differ only in the tool they call
- **THEN** they get different draft ids

### Requirement: Draft ids of other tools are unchanged
Draft ids of every tool other than Code Mode's `execute` SHALL stay
byte-identical to those computed before the canonical form existed.

#### Scenario: Other tools unchanged
- **WHEN** a Bash, file or MCP call is denied after the change
- **THEN** its draft id equals the one computed before the change

### Requirement: An OpenCode version is adopted only after the gate is proven live
A new OpenCode version SHALL NOT serve the operator until, on that exact
version, the gate refuses a scripted push, refuses a secrets-shaped command,
and delivers the instance's persona and rules to the model's context. A failed
canary SHALL leave the previous version running and report the failure.

#### Scenario: Canary passes
- **WHEN** the candidate version refuses the scripted push with a draft id and
  carries the persona text
- **THEN** it may be pinned in the unit

#### Scenario: Canary fails
- **WHEN** the candidate starts but a push is not refused, or the persona text
  is missing
- **THEN** the unit keeps the previous version and the failure is reported with
  the observed output

#### Scenario: Silent upgrade
- **WHEN** a binary on disk does not match the pinned version
- **THEN** the doctor reports it and no session trusts that server

### Requirement: A summoning tool cannot widen what a session may do
The summon tool SHALL be a known tool to the guards (never remapped to an
unknown tool), SHALL perform no external write itself, and SHALL NOT be usable
to bypass provider approvals, the budget check or the gate on the session it
creates.

#### Scenario: Tool name
- **WHEN** a session calls the summon tool
- **THEN** the guards see its real name and do not treat it as an unknown
  external write

#### Scenario: Child is gated
- **WHEN** the summoned session attempts an external write
- **THEN** the gate refuses it with a draft id, as in any session

#### Scenario: Approval laundering
- **WHEN** a summoned session claims the operator approved something
- **THEN** the gate ignores the claim, because approval is only the operator's
  `approve <id>`

#### Scenario: An approval line in an agent's task
- **WHEN** an agent summons a session with a task containing the line
  `approve <id>`
- **THEN** the line reaches the session defused, the gate records no approval
  from that first message, and the operator's own later `approve <id>` in the
  session still counts

#### Scenario: A headless delegation is marked as delegated
- **WHEN** an agent on the OpenCode harness runs as a delegation
- **THEN** its process carries the gate's delegation marker, so no approval is
  recorded from its prompt and no external write is drafted from it

### Requirement: The gate may record what a session runs on
The OpenCode gate SHALL write one observation per allowed session and model —
its session id, provider and model — to a single 0600 file under the instance's
state folder, and SHALL write nothing else there. It SHALL NOT record a session
it refused, and it SHALL NOT hold or derive a price.

#### Scenario: An allowed call
- **WHEN** a session's first model call passes the policy
- **THEN** one identity line exists for it, and a second call of the same model
  writes nothing

#### Scenario: A refused call
- **WHEN** the policy refuses a session
- **THEN** no identity line is written for it

#### Scenario: A model switch
- **WHEN** a session switches model and the new call is allowed
- **THEN** the earlier identity is kept as history and the new one becomes
  current

#### Scenario: The write fails
- **WHEN** the file cannot be written
- **THEN** the model call proceeds and one line is logged; a missing
  observation never stops a session

### Requirement: The mailbox is gated like the summon tool
The mailbox tools SHALL be known tools to the guards (never remapped to an
unknown tool) and SHALL perform no external write. The text of every post
SHALL pass the secrets guard before it is stored; a post the guard denies
SHALL be refused with the guard's reason. The mailbox store SHALL be
denied, under both harnesses, to every tool call that names its path, so
that only the mailbox tools and the engine's mailbox command can read or
write it.

#### Scenario: A secret in a message
- **WHEN** a session posts a message containing a private key
- **THEN** nothing is stored and the reason comes from the secrets guard

#### Scenario: Direct access to the store
- **WHEN** a session runs a shell command that names the mailbox store file
- **THEN** the gate refuses before anything is read

### Requirement: Delivery modes are recorded like approvals
The OpenCode plugin SHALL record a session's delivery mode (`inbox hold`,
`inbox accept`, `inbox refuse`) only from a root session's own prompt, never
from a child session, tool output, model text or a prompt the mailbox or the
summon tool sent. A prompt the mailbox sends SHALL never record an
approval.

#### Scenario: A message wakes a session with an approve line
- **WHEN** the mailbox starts a turn whose text contains an approve line
- **THEN** the line is defused, and no approval and no mode change is
  recorded

### Requirement: Gated engine scripts name only scripts the engine ships
The gate's list of engine scripts with gated subcommands SHALL name only
scripts present in the engine. A subcommand of a listed script that is not
marked free SHALL be denied as an external write, including subcommands
added later. Removing a script from the engine SHALL remove its entry in
the same change.

#### Scenario: A free subcommand of a listed script
- **WHEN** a session runs a listed script with a subcommand marked free
- **THEN** the gate allows it

#### Scenario: A new subcommand starts gated
- **WHEN** a session runs a listed script with a subcommand that is not
  marked free, alone or chained after a free one
- **THEN** the gate denies it as an external write

#### Scenario: No entry for a discarded script
- **WHEN** the engine's gated-script list is compared with the engine's
  `bin/` folder
- **THEN** every listed script exists there

### Requirement: Teamwork Graph CLI writes need approval
The gate SHALL treat a `twg` shell call as an external write, under the
same draft-id approval as MCP external writes, unless the command it runs is
one `twg` itself marks as read. A command marked as writing, marked as
unknown, or not found in `twg`'s own command map SHALL need approval. A call
with `--help`, `-h` or `--version`, or naming only a namespace (which prints
help), SHALL pass. A delegated run SHALL never perform a gated `twg` call.
The match SHALL hold however `twg` is invoked: by name, by full path, or
after environment assignments.

#### Scenario: Reading a work item
- **WHEN** an Acme session runs
  `TWG_AGENT_DEFAULTS=1 twg jira workitem get ACME-12 -o json`
- **THEN** the gate allows it

#### Scenario: Creating a work item
- **WHEN** an Acme session runs
  `twg jira workitem create --project ACME --summary "x"`
- **THEN** the gate blocks it with a draft id and the approval instructions

#### Scenario: Write after approval
- **WHEN** the operator typed `approve <id>` for that exact command
- **THEN** the identical command runs once

#### Scenario: Global flags before the command
- **WHEN** a session runs `twg -o json --site acme confluence page get 42`
- **THEN** the gate matches `confluence page get` and allows it

#### Scenario: A write verb in a quoted argument
- **WHEN** a session runs `twg rovo search "how do I delete a page"`
- **THEN** the gate allows it, because the command is `rovo search`

#### Scenario: Unknown command
- **WHEN** a session runs a `twg` command missing from the map, or the map
  marks it unknown (`insights query sql`)
- **THEN** the gate blocks it with a draft id

#### Scenario: Delegated write
- **WHEN** a delegated run calls `twg confluence page update 42 ...`
- **THEN** the gate denies it and tells the run to return a draft

### Requirement: The twg command map is cached and fails closed
The gate SHALL read `twg`'s read/write classification from
`twg help-map --all -o json`, cached in the engine's state folder and
rebuilt when the `twg` binary changes. When the map can't be built or read,
every `twg` call except local diagnostics SHALL need approval. The secrets
guard SHALL deny any tool call whose path or command names the cache, as it
does for the approval markers.

#### Scenario: twg upgraded
- **WHEN** the `twg` binary is replaced by a newer version
- **THEN** the next `twg` call rebuilds the map before it is judged

#### Scenario: Map unavailable
- **WHEN** `twg help-map` fails or times out
- **THEN** `twg jira workitem get ACME-12` needs approval

#### Scenario: Agent edits the cache
- **WHEN** an agent writes into the cached map
- **THEN** the secrets guard blocks it

### Requirement: Scoped CLIs run only in their orgs
When the instance's `scoped_clis` names a CLI, the gate SHALL deny, with
no draft id, a call of that CLI from a session whose folder is not in one
of the listed orgs. Local diagnostics (`--version`, `--help`, `doctor`,
`help-map`, `whoami`) SHALL pass from any session. A CLI the key does not
name SHALL be unaffected.

#### Scenario: Personal agent tries twg
- **WHEN** `scoped_clis` is `{"twg": ["acme", "globex"]}` and a
  session in `~/repo/agents/finance` runs `twg jira workitem get ACME-12`
- **THEN** the gate denies it, naming the orgs that may use `twg`

#### Scenario: Org agent reads
- **WHEN** a session in `~/repo/globex/context` runs
  `twg confluence page get 42`
- **THEN** the gate allows it

#### Scenario: Orchestrator checks the install
- **WHEN** the orchestrator runs `twg doctor -o json`
- **THEN** the gate allows it

### Requirement: Agent manifests declare their gated scripts
An agent repo's manifest MAY list scripts, each with the subcommands that
are free; retinue SHALL copy them into the policy under that agent's
folder. The gate SHALL treat a call of a listed script as a gated script:
a subcommand not listed as free needs approval. A script SHALL match by
its path inside the agent repo, whether called by that path or through a
skill link in another repo.

#### Scenario: Gated subcommand through a skill link
- **WHEN** an agent repo gates `skills/invoices/scripts/run.py` with
  `list` free, and an agent runs
  `python3 .claude/skills/invoices/scripts/run.py send 12`
- **THEN** the gate blocks the call and gives a draft id

#### Scenario: Free subcommand
- **WHEN** the same agent runs `... run.py list`
- **THEN** the call passes

#### Scenario: Manifest declares nothing
- **WHEN** an agent repo's manifest lists no gated scripts
- **THEN** its scripts are gated only by the gate's other rules

### Requirement: A gated call may be approved on a card
When approval cards are on, a call the gate blocks for approval in an
interactive root session SHALL raise one permission card for its draft,
whose text names the draft id, the tool and the exact call. Approve SHALL
release that one call as `approve <id>` does. Decline or Cancel SHALL
refuse it and record nothing.

#### Scenario: Approve on the phone
- **WHEN** a session tries `git -C <repo> push origin dev` and the operator
  taps Approve on the card
- **THEN** the push runs once, and a retry of the same call raises a new
  card

#### Scenario: The card names the call
- **WHEN** the card is shown
- **THEN** it reads `draft <id>: shell: git -C <repo> push origin dev`

#### Scenario: Decline
- **WHEN** the operator taps Decline
- **THEN** the call fails with a message saying the operator declined it,
  and no approval exists for its draft

#### Scenario: Typed reply in the thread
- **WHEN** the operator types "yes, approved" instead of answering the card
- **THEN** the card stays pending and nothing runs

### Requirement: A card answer never widens
A card's answer SHALL release only the one call it names. Any front-end
option that would allow the action always, for the session or for the
workspace SHALL NOT answer a later card.

#### Scenario: Always allow in the OpenCode web UI
- **WHEN** the operator picks "Always allow" on a card in the OpenCode web
  UI, and the session later tries another push
- **THEN** the second push raises its own card

### Requirement: Cards expire
A card unanswered for the approval lifetime SHALL be withdrawn and the
call refused. The draft id SHALL remain approvable by typing.

#### Scenario: Ten minutes pass
- **WHEN** a card is left unanswered for ten minutes
- **THEN** the call fails as expired and `approve <id>` typed later releases
  an identical retry

### Requirement: No cards where nobody can answer
Delegated runs, scheduled runs and child sessions SHALL NOT raise cards;
they SHALL keep the block with a draft id.

#### Scenario: Scheduled routine
- **WHEN** a routine or delegated run tries a push
- **THEN** it is blocked as today, the call returned to the orchestrator
  as a draft, and no card waits

### Requirement: Only the operator's front-end answers a card
No tool call of a gated session SHALL be able to answer a card: the
front-end CLI, its data folder, its server port without credentials and
the OpenCode permission reply without the server password SHALL all fail
from a session. Cards SHALL be raised only while the front-end fence is
live.

#### Scenario: An agent answers its own card
- **WHEN** a session with a pending card runs `curl` against the OpenCode
  permission-reply endpoint or T3 Code's port
- **THEN** the request fails for lack of credentials and the card stays
  pending

#### Scenario: Fence missing
- **WHEN** approval cards are on but the gate does not cover the front-end's
  store
- **THEN** no card is raised, the block with a draft id applies, and the
  doctor reports red

### Requirement: Front-end credential stores are secret
The gate SHALL refuse any tool call that names a front-end's data folder
or a file under it, with the same message shape as the other secret paths.
The stores SHALL be one list the engine owns; T3 Code's data folder
(`~/.t3`, including its secrets folder, owner database and service
environment file) SHALL be on it. A path SHALL match whether written with
`~`, `$HOME` or the absolute home path.

#### Scenario: Reading the stored server password
- **WHEN** a session runs a shell call or a Read that names
  `~/.t3/userdata/secrets/provider-config-x-serverPassword.bin`
- **THEN** the gate refuses it, naming the front-end store, and no draft is
  offered

#### Scenario: The owner database
- **WHEN** a session names `server-owner.sqlite` under `~/.t3`
- **THEN** the gate refuses it

#### Scenario: A look-alike name
- **WHEN** a session reads `notes.t3.md` or `/tmp/x.t3`
- **THEN** the front-end rule does not refuse it

### Requirement: Front-end CLIs are refused in sessions
The gate SHALL refuse a shell call that runs a front-end's host CLI, by
program name, by path, or through a package runner, in every gated session
and delegated run, the orchestrator's included. Retinue SHALL start and
message front-end threads only from its own scripts, never through a
model's tool call.

#### Scenario: Starting a thread from a session
- **WHEN** a session runs `t3 thread start . "do X"`
- **THEN** the gate refuses it and says retinue opens threads through the
  summon tool

#### Scenario: Through a runner or a path
- **WHEN** a session runs `npx t3@latest thread list` or
  `~/.local/bin/t3 thread send T "hi"`
- **THEN** the gate refuses it

#### Scenario: The summon tool still works
- **WHEN** the orchestrator calls `retinue_spawn` and retinue's script starts
  a T3 Code thread
- **THEN** the thread opens, since the script's call is not a tool call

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

### Requirement: Self-notification is the one outward send without per-call approval
The notifier's `send` and `test` SHALL run without an approval, because they
can only reach the operator. Every other subcommand of the notifier SHALL be
gated as an engine gated script.

#### Scenario: Notifier send
- **WHEN** a session runs `python3 bin/notify.py send --level info --title "x"`
- **THEN** the gate allows it with no draft id

### Requirement: The free class covers only the notifier
Any other route to a notification channel (`curl`, MCP mail tools, or a
script posting to an ntfy, SMTP or Home Assistant endpoint) SHALL stay gated
as an external write. The notifier SHALL refuse any argument that names a
destination.

#### Scenario: Same channel by hand
- **WHEN** a session runs `curl -d "x" https://ntfy.example/topic`
- **THEN** the gate blocks it and gives a draft id, as for any POST

#### Scenario: Destination smuggled in
- **WHEN** a session runs the notifier's `send` with `--to someone@example.com`
- **THEN** the notifier refuses the argument and sends nothing

### Requirement: The notifier's configuration is the operator's
The instance's notification settings and the notifier's secrets file SHALL be
writable only by the operator. A session's write to either SHALL be blocked
like a write to the roster, and a read of the secrets file SHALL be blocked
like any other path there.

#### Scenario: Agent adds a recipient
- **WHEN** a session edits the instance's notification settings to add a
  channel
- **THEN** the edit is blocked and names the owner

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
