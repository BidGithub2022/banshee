"""Helpers shared by the hook tests."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".kiro" / "hooks" / "scripts"


def run_script(name, event, cwd):
    payload = event if isinstance(event, str) else json.dumps(event)
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name)],
        input=payload, cwd=cwd, capture_output=True, text=True,
    )


def git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
