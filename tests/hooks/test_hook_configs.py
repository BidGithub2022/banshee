import json
import re

import pytest

from hookutil import ROOT

HOOKS_DIR = ROOT / ".kiro" / "hooks"
TRIGGERS = {"SessionStart", "Stop", "UserPromptSubmit", "PreTaskExec", "PostTaskExec",
            "PreToolUse", "PostToolUse", "PostFileCreate", "PostFileSave", "PostFileDelete"}
FILE_TRIGGERS = {"PostFileCreate", "PostFileSave", "PostFileDelete"}
HOOK_FILES = sorted(HOOKS_DIR.glob("*.json"))


def hooks():
    for path in HOOK_FILES:
        for hook in json.loads(path.read_text())["hooks"]:
            yield path.name, hook


def test_no_legacy_hook_files_left():
    assert not list(HOOKS_DIR.glob("*.kiro.hook"))
    assert len(HOOK_FILES) == 5


@pytest.mark.parametrize("path", HOOK_FILES, ids=lambda p: p.name)
def test_schema(path):
    data = json.loads(path.read_text())
    assert data["version"] == "v1"
    for hook in data["hooks"]:
        assert hook["name"] and hook["trigger"] in TRIGGERS
        action = hook["action"]
        assert action["type"] in {"command", "agent"}
        assert action.get("command" if action["type"] == "command" else "prompt")


def test_command_scripts_exist():
    for _, hook in hooks():
        if hook["action"]["type"] == "command":
            script = hook["action"]["command"].split()[-1]
            assert (ROOT / script).is_file(), script


def test_file_matchers_compile():
    for name, hook in hooks():
        if hook["trigger"] in FILE_TRIGGERS:
            re.compile(hook["matcher"])


def matcher(name):
    (hook,) = json.loads((HOOKS_DIR / name).read_text())["hooks"]
    return re.compile(hook["matcher"])


@pytest.mark.parametrize("path,hit", [
    ("src/banshee/scoring/rules.py", True),
    ("/abs/banshee/src/banshee/scoring/reason.py", True),
    ("tests/scoring/test_score.py", True),
    ("src/banshee/adapters/cli.py", False),
    ("README.md", False),
])
def test_scoring_matcher(path, hit):
    assert bool(matcher("test-on-scoring-change.json").search(path)) is hit


@pytest.mark.parametrize("path,hit", [
    ("src/banshee/adapters/cli.py", True),
    ("data/demo_seed.json", True),
    ("README.md", False),
    ("src/banshee/ui/static/style.css", False),
])
def test_secret_check_matcher(path, hit):
    assert bool(matcher("secret-check.json").search(path)) is hit
