import subprocess

import pytest

from hookutil import ROOT, SCRIPTS, git, run_script

# Built from pieces so this file never looks like it holds a secret.
FAKE_AWS_KEY = "AKIA" + "Z" * 16
FAKE_HOME = "/" + "Users/alice/project"
FAKE_CREDENTIAL = "pass" + 'word = "' + "x" * 16 + '"'


def guard(repo, command):
    event = {"tool_name": "execute_bash", "cwd": str(repo), "tool_input": {"command": command}}
    return run_script("commit_guard.py", event, repo)


def test_non_git_commands_pass(repo):
    (repo / "leak.txt").write_text(FAKE_AWS_KEY)
    for command in ["ls -la", "git status", "git log --oneline", "pytest -q"]:
        assert guard(repo, command).returncode == 0


def test_malformed_event_does_not_block(repo):
    assert run_script("commit_guard.py", "not json", repo).returncode == 0
    assert run_script("commit_guard.py", {"tool_input": "x"}, repo).returncode == 0


def test_clean_commit_passes(repo):
    (repo / "app.py").write_text("print('hi')\n")
    assert guard(repo, "git add -A && git commit -m ok").returncode == 0


@pytest.mark.parametrize("content,expected", [
    (FAKE_AWS_KEY, "AWS access key"),
    (FAKE_CREDENTIAL, "hard-coded credential"),
    (FAKE_HOME, "home-directory path"),
    ("-----BEGIN " + "RSA PRIVATE KEY-----", "private key"),
])
def test_secret_like_content_blocks_commit(repo, content, expected):
    (repo / "config.py").write_text(content + "\n")
    result = guard(repo, "git add -A && git commit -m leak")
    assert result.returncode == 2
    assert "config.py" in result.stderr and expected in result.stderr


def test_staged_and_modified_files_are_checked(repo):
    (repo / "README.md").write_text(FAKE_AWS_KEY)
    assert guard(repo, "git commit -am x").returncode == 2
    git(repo, "add", "README.md")
    assert guard(repo, "git commit -m x").returncode == 2


@pytest.mark.parametrize("name", [".env", "data/reputation.db", "server.pem", ".kiro/settings/mcp.json", ".venv/bin/python"])
def test_sensitive_files_block_commit(repo, name):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n")
    result = guard(repo, "git add -A && git commit -m x")
    assert result.returncode == 2 and "sensitive file" in result.stderr


def test_env_example_and_ignored_files_are_fine(repo):
    (repo / ".env.example").write_text("BANSHEE_DB=data/reputation.db\n")
    (repo / ".gitignore").write_text(".env\n")
    (repo / ".env").write_text("TOKEN=real\n")
    assert guard(repo, "git add -A && git commit -m x").returncode == 0


def test_machine_local_identity_blocks_commit(repo):
    git(repo, "config", "user.email", "me@My-MacBook.local")
    (repo / "a.txt").write_text("a\n")
    result = guard(repo, "git commit -am x")
    assert result.returncode == 2 and "machine-local" in result.stderr


def test_git_dash_c_form_is_recognized(repo):
    (repo / "a.txt").write_text(FAKE_AWS_KEY)
    assert guard(repo, f"git -C {repo} commit -m x").returncode == 2


@pytest.fixture
def pushed_repo(repo, tmp_path):
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-q", "-u", "origin", "main")
    return repo


def test_clean_push_passes(pushed_repo):
    (pushed_repo / "b.txt").write_text("fine\n")
    git(pushed_repo, "add", "-A")
    git(pushed_repo, "commit", "-q", "-m", "fine")
    assert guard(pushed_repo, "git push origin main").returncode == 0


def test_push_with_secret_in_unpushed_commit_blocks(pushed_repo):
    (pushed_repo / "b.txt").write_text(FAKE_AWS_KEY + "\n")
    git(pushed_repo, "add", "-A")
    git(pushed_repo, "commit", "-q", "-m", "oops")
    result = guard(pushed_repo, "git push origin main")
    assert result.returncode == 2 and "AWS access key" in result.stderr


def test_push_with_local_identity_blocks(pushed_repo):
    git(pushed_repo, "config", "user.email", "me@My-MacBook.local")
    (pushed_repo / "b.txt").write_text("fine\n")
    git(pushed_repo, "add", "-A")
    git(pushed_repo, "commit", "-q", "-m", "x")
    assert guard(pushed_repo, "git push").returncode == 2


def test_push_of_already_pushed_history_passes(pushed_repo):
    assert guard(pushed_repo, "git push").returncode == 0


def test_guard_and_tests_do_not_flag_themselves(repo):
    for source in [SCRIPTS / "commit_guard.py", ROOT / "tests" / "hooks" / "test_commit_guard.py"]:
        (repo / source.name).write_text(source.read_text())
    assert guard(repo, "git add -A && git commit -m x").returncode == 0
