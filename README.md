# retinue-gate

An approval gate for coding agents. It judges every tool call an agent
makes, before the call runs, against one policy file you own. External
writes (pushes, mail, MCP writes) and writes outside the agent's folder
are held until you approve them. Secret paths are denied outright.

Working name. Split out of the retinue engine, which generates the policy
for its agents; the gate itself knows nothing of retinue and works with a
hand-written policy.

## Contents

- [Requirements](#requirements)
- [Limits](#limits)
- [Harnesses](#harnesses)
- [Install](#install)
- [Quick start](#quick-start)
- [Approving](#approving)
- [Commands](#commands)
- [Repository layout](#repository-layout)
- [Development](#development)
- [Security notes](#security-notes)
- [Related repositories](#related-repositories)
- [License](#license)

## Requirements

- Python 3.10+ on the system `python3`; the hooks use the standard library
  only.
- Claude Code and/or OpenCode as the harness being gated.
- `bun`, only to run the OpenCode plugin's tests.

## Limits

The gate guards tool calls. **It is not a sandbox.**

- Shell rules parse the literal command text. A command built or run
  indirectly is not caught: `eval` (of base64 or anything else),
  `sh -c` / `bash -c "git push"`, a variable in the program word
  (`X=push; git $X`), text piped into a shell, or a script that pushes.
  For what it does catch, your approval is the real control.
- Routes no guard sees are out of its reach: a program that writes
  somewhere on its own, a tool the harness runs without its pre-tool hook,
  a harness that stops honouring the hook after an update.
- A harness counts as gated only after its probe was denied on the
  installed version; `gate_cli.py status` says which.

## Harnesses

| Harness | Adapter | Probe |
|---|---|---|
| Claude Code | `PreToolUse` and `UserPromptSubmit` hooks (`gate/settings.example.json`) | `python3 gate/gate_cli.py probe claude` |
| OpenCode | the plugin in `gate/opencode` | the canary in the retinue engine |

A harness without a hook that runs before every tool call gets no adapter
and is reported as ungated.

## Install

1. Check it out somewhere stable, e.g. `~/repo/agents/retinue-gate`.
2. Claude Code: copy `gate/settings.example.json` into the agent repo's
   `.claude/settings.json`, with `<path-to-gate>` replaced by the checkout.
3. Write a policy at `~/.config/retinue-gate/gate.json` (or name one in
   `RETINUE_GATE_POLICY`). The smallest one:

   ```json
   {"version": 1, "agents": {"me": {"folder": "/home/me/work"}}}
   ```

   Unknown keys are refused by name. With no policy, or one that won't
   parse, the gate fails closed: external writes and writes outside the
   session's folder are denied and no approval is recorded.

## Quick start

```bash
git clone <gate-url> ~/repo/agents/retinue-gate
cd ~/repo/agents/retinue-gate
python3 gate/gate_cli.py status
python3 gate/gate_cli.py probe claude
```

Write the minimal policy shown under Install first, then wire the hooks
into an agent repo.

## Approving

A held call names a draft id. Approve it one of two ways, then have the
agent retry the identical call:

- type `approve <id>` as your own prompt, in a harness whose prompt hook
  sees only what you type (Claude Code);
- or run `python3 gate/gate_cli.py approve <id>` in your own terminal,
  outside any agent session. It refuses inside a harness, without a
  terminal, and in a delegated run, and asks you to type the id again.

An approval is one-use, bound to the exact call, and expires after ten
minutes. No tool call can reach the approvals folder or run `approve`.

## Commands

```
python3 gate/gate_cli.py status          # policy, harnesses, drafts, approvals
python3 gate/gate_cli.py probe claude    # prove Claude Code honours the hooks
python3 gate/gate_cli.py approve <id>    # from your own terminal only
python3 gate/gate_cli.py check-write <path> --agent-folder <dir>
                                         # for tools writing from inside a process: 0 yes, 1 no
```

## Repository layout

| Path | Holds |
|---|---|
| `gate/` | the guards (`guard_external_writes.py`, `guard_secrets.py`, `guard_state_owners.py`, `guard_write_grants.py`), the policy loader (`policy.py`), the CLI (`gate_cli.py`), approval handling and `settings.example.json` |
| `gate/opencode/` | the OpenCode plugin (TypeScript) and its tests |
| `tests/` | the standalone Python suite |
| `openspec/` | specs and change proposals |
| `VERSION` | the released version |

## Development

```bash
make test           # both of the following
make test-python    # python3 -m pytest -q tests
make test-plugin    # bun test in gate/opencode; fails without bun
```

Hooks run on the system `python3` (3.10+), standard library only. Work
lands on `main`. A behaviour change starts as an OpenSpec change under
`openspec/changes/`. The retinue engine pins one version of this repo.

## Security notes

- A policy that is missing or does not parse fails closed.
- An approval is one-use, bound to the exact call, and expires in ten
  minutes; no tool call can reach the approvals folder.
- Keep secrets and personal data out of the policy file and out of issues.
- See [Limits](#limits): this is a tool-call guard, not a sandbox.

## Related repositories

- `retinue`: the engine that generates this gate's policy for its agents
  and pins a version of it.

## License

Apache-2.0; see the `LICENSE` file.
