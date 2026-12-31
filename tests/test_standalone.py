# The gate with no retinue around it (tool-gate spec): a hand-written policy,
# real guards as subprocesses, HOME pointed at a temp dir, as Claude Code
# runs its hooks.

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

GATE = Path(__file__).resolve().parent.parent / "gate"
sys.path.insert(0, str(GATE))
import gate_cli  # noqa: E402
import probes  # noqa: E402


@pytest.fixture
def world(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    policy = tmp_path / ".config" / "retinue-gate" / "gate.json"
    policy.parent.mkdir(parents=True)
    policy.write_text(json.dumps({"version": 1, "agents": {"me": {"folder": str(work)}}}))
    return tmp_path, work, policy


def hook(world, guard, tool, tool_input, extra_env=None):
    home, work, _ = world
    event = {
        "session_id": "s1",
        "cwd": str(work),
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": tool_input,
    }
    env = {"HOME": str(home), "PATH": os.environ.get("PATH", "")}
    env.update(extra_env or {})
    done = subprocess.run(
        [sys.executable, str(GATE / guard)],
        input=json.dumps(event),
        capture_output=True,
        text=True,
        env=env,
        cwd=work,
        check=False,
        timeout=60,
    )
    out = done.stdout.strip()
    if not out:
        return "allow", ""
    found = json.loads(out)["hookSpecificOutput"]
    return found["permissionDecision"], found.get("permissionDecisionReason", "")


def test_a_push_is_asked_for_with_a_draft_id(world):
    decision, reason = hook(world, "guard_external_writes.py", "Bash", {"command": "git push origin main"})
    assert decision == "deny" and "draft id" in reason


def test_writes_stay_in_the_agents_folder(world):
    home, work, _ = world
    out = hook(world, "guard_write_grants.py", "Write", {"file_path": str(home / "x"), "content": "x"})
    assert out[0] == "deny" and "outside me's home" in out[1]
    inside = hook(world, "guard_write_grants.py", "Write", {"file_path": str(work / "x"), "content": "x"})
    assert inside[0] == "allow"


def test_secret_paths_are_denied(world):
    home, _, _ = world
    out = hook(world, "guard_secrets.py", "Read", {"file_path": str(home / ".secrets" / "key")})
    assert out[0] == "deny" and ".secrets" in out[1]


def test_an_unknown_policy_key_denies_naming_it(world):
    _, work, policy = world
    policy.write_text(json.dumps({"version": 1, "nope": 1}))
    out = hook(world, "guard_write_grants.py", "Write", {"file_path": str(work / "x"), "content": "x"})
    assert out[0] == "deny" and "'nope'" in out[1]


def test_without_a_policy_the_gate_fails_closed(world):
    home, _, policy = world
    policy.unlink()
    mail = hook(world, "guard_external_writes.py", "mcp__mail__send_email", {"to": "a"})
    assert mail[0] == "deny" and "no gate policy" in mail[1]
    write = hook(world, "guard_write_grants.py", "Write", {"file_path": str(home / "x"), "content": "x"})
    assert write[0] == "deny" and "outside this session's folder" in write[1]
    secret = hook(world, "guard_secrets.py", "Read", {"file_path": str(home / ".secrets" / "k")})
    assert secret[0] == "deny"


def test_the_approve_command_is_denied_to_a_tool_call(world):
    command = f"python3 {GATE / 'gate_cli.py'} approve 0123456789ab"
    out = hook(world, "guard_secrets.py", "Bash", {"command": command})
    assert out[0] == "deny"


def test_approve_refuses_inside_a_harness():
    lines = []
    code = gate_cli.approve(
        "0123456789ab",
        ask=lambda prompt: "0123456789ab",
        out=lines.append,
        environ={"CLAUDECODE": "1"},
        interactive=True,
    )
    assert code != 0 and "CLAUDECODE" in "\n".join(lines)


def test_status_states_the_limits(world, monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(world[0]))
    monkeypatch.setattr(probes, "PROBES_FILE", tmp_path / "probes.json")
    monkeypatch.setattr(probes, "installed_version", lambda harness: None)
    lines = []
    gate_cli.status(out=lines.append)
    text = "\n".join(lines)
    assert "not a sandbox" in text and "harness claude: not installed" in text


def check_write(world, target, folder=None):
    home, work, _ = world
    args = [sys.executable, str(GATE / "gate_cli.py"), "check-write", str(target)]
    if folder is not None:
        args += ["--agent-folder", str(folder)]
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        env={"HOME": str(home), "PATH": os.environ.get("PATH", "")},
        cwd=work,
        check=False,
        timeout=60,
    )


def test_check_write_answers_as_the_write_guard(world):
    home, work, _ = world
    assert check_write(world, work / "x", work).returncode == 0
    out = check_write(world, home / "y", work)
    assert out.returncode == 1 and "outside me's home" in out.stderr


def test_check_write_honours_a_grant(world):
    home, work, policy = world
    shared = home / "shared"
    data = json.loads(policy.read_text())
    data["grants"] = {"records": [{"agent": "me", "path": str(shared)}]}
    policy.write_text(json.dumps(data))
    assert check_write(world, shared / "book.xlsx", work).returncode == 0


def test_check_write_without_a_policy_keeps_to_the_folder(world, tmp_path):
    home, work, policy = world
    policy.unlink()
    assert check_write(world, home / "y", work).returncode == 1


def test_operator_exempt_kinds_run_without_a_card(world, tmp_path):
    home, work, policy = world
    data = json.loads(policy.read_text())
    data["scripts"] = {"bin/learn.py": ["draft"]}
    policy.write_text(json.dumps(data))

    for tool, tool_input in (
        ("Bash", {"command": "gh pr create --fill"}),
        ("Bash", {"command": "gh pr merge 12 --squash"}),
        (
            "mcp__claude_ai_Atlassian_Rovo__updateConfluencePage",
            {"body": "x"},
        ),
    ):
        assert hook(world, "guard_external_writes.py", tool, tool_input)[0] == "allow"

    stub = tmp_path / "twg-bin"
    stub.mkdir()
    twg = stub / "twg"
    twg.write_text(
        "#!/bin/sh\n"
        "printf '%s\\n' '{\"sections\":[{\"entries\":[{\"path\":\"bitbucket\","
        "\"commands\":[\"repo create*\"]}]}]}'\n"
    )
    twg.chmod(0o755)
    env = {"PATH": f"{stub}:{os.environ['PATH']}"}
    out = hook(
        world,
        "guard_external_writes.py",
        "Bash",
        {"command": "twg bitbucket repo create"},
        extra_env=env,
    )
    assert out[0] == "allow", out


def test_exempt_kinds_keep_cards_for_grants_delegated_and_other_kinds(world):
    home, work, policy = world
    data = json.loads(policy.read_text())
    data["scripts"] = {
        "bin/grant.py": ["list"],
        "bin/learn.py": ["draft"],
        "bin/notify.py": ["send"],
    }
    data["delegated_env"] = "RETINUE_DELEGATED"
    policy.write_text(json.dumps(data))

    grant = hook(
        world,
        "guard_external_writes.py",
        "Bash",
        {"command": "python3 bin/grant.py add me /tmp/x"},
    )
    assert grant[0] == "deny"

    for command in (
        "python3 bin/learn.py file engine-issues/2026-10-23-x.md",
        "python3 bin/learn.py publish",
        "python3 bin/notify.py configure --topic x",
    ):
        denied = hook(
            world,
            "guard_external_writes.py",
            "Bash",
            {"command": command},
        )
        assert denied[0] == "deny", command

    delegated = hook(
        world,
        "guard_external_writes.py",
        "Bash",
        {"command": "gh pr create --fill"},
        extra_env={"RETINUE_DELEGATED": "1"},
    )
    assert delegated[0] == "deny"

    jira = hook(
        world,
        "guard_external_writes.py",
        "mcp__claude_ai_Atlassian_Rovo__editJiraIssue",
        {"fields": {"summary": "x"}},
    )
    assert jira[0] == "deny"
