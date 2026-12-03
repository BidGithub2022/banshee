"""Kiro PreToolUse hook: block git commit or push that would publish sensitive data.

Reads the hook event as JSON on stdin. For shell commands that run
`git commit` or `git push`, it checks what would be published:

- commit: every staged, changed or untracked (not ignored) file, because the
  same command often runs `git add -A` first
- push: the commits not yet on the branch's upstream

It blocks the command (exit 2, reasons on stderr) when it finds secret-like
strings, sensitive files, home-directory paths, or a machine-local commit
identity. Otherwise it exits 0 and the command runs.

Patterns are built from split strings so this file does not match itself.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

GIT_PUBLISH = re.compile(r"\bgit\b[^;&|\n]*?\b(commit|push)\b")
MAX_FILE_BYTES = 1_000_000
MAX_REPORTED = 10

SECRET_PATTERNS: List[Tuple[str, "re.Pattern[str]"]] = [
    ("AWS access key", re.compile(r"\bAKI" + r"A[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh" + r"[pousr]_[A-Za-z0-9]{30,}")),
    ("GitHub token", re.compile(r"\bgithub" + r"_pat_[A-Za-z0-9_]{20,}")),
    ("API key (sk-...)", re.compile(r"\bs" + r"k-[A-Za-z0-9_-]{20,}")),
    ("Slack token", re.compile(r"\bxo" + r"x[abprs]-[A-Za-z0-9-]{10,}")),
    ("private key", re.compile("-----BEGIN " + r"[A-Z ]*PRIVATE KEY-----")),
    (
        "hard-coded credential",
        re.compile(
            r"(?i)\b(api[_-]?key|sec" + r"ret|tok" + r"en|passw(or)?d)\b"
            r"\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"
        ),
    ),
]
HOME_PATH = re.compile("/" + r"(Users|home)/[A-Za-z0-9._-]+/")
SENSITIVE_PATH = re.compile(
    r"(^|/)\.env$|\.db$|\.db\.tmp$|\.pem$|\.key$|\.p12$|(^|/)id_(rsa|ed25519)"
    r"|^\.kiro/settings/mcp\.json$|(^|/)\.venv[^/]*/"
)


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, errors="replace"
    )
    return result.stdout


def scan_text(label: str, text: str) -> List[str]:
    findings = []
    for name, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            findings.append(f"{label}: possible {name}")
    if HOME_PATH.search(text):
        findings.append(f"{label}: contains a home-directory path")
    return findings


def bad_identity(email: str) -> bool:
    return not email or "@" not in email or email.endswith(".local")


def ident_email(ident: str) -> str:
    match = re.search(r"<([^>]*)>", ident)
    return match.group(1) if match else ""


def commit_findings(root: Path) -> List[str]:
    findings = []
    for var in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        email = ident_email(git(root, "var", var))
        if bad_identity(email):
            findings.append(f"commit identity uses a machine-local address ({email or 'none'})")
            break

    names = set()
    for args in (
        ["diff", "--cached", "--name-only"],
        ["diff", "--name-only"],
        ["ls-files", "--others", "--exclude-standard"],
    ):
        names.update(line for line in git(root, *args).splitlines() if line)

    for name in sorted(names):
        if SENSITIVE_PATH.search(name):
            findings.append(f"{name}: sensitive file should not be committed")
            continue
        path = root / name
        if not path.is_file() or path.stat().st_size > MAX_FILE_BYTES:
            continue
        findings.extend(scan_text(name, path.read_bytes().decode("utf-8", "replace")))
    return findings


def push_findings(root: Path) -> List[str]:
    upstream = git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}").strip()
    revs = f"{upstream}..HEAD" if upstream else "HEAD"
    findings = []

    for email in set(git(root, "log", revs, "--format=%ae%n%ce").split()):
        if bad_identity(email):
            findings.append(f"unpushed commits use a machine-local address ({email})")

    for name in set(git(root, "log", revs, "--name-only", "--format=").split("\n")):
        if name and SENSITIVE_PATH.search(name):
            findings.append(f"{name}: sensitive file in unpushed commits")

    added = "\n".join(
        line[1:]
        for line in git(root, "log", revs, "-p", "--format=").splitlines()
        if line.startswith("+") and not line.startswith("+++")
    )
    findings.extend(scan_text("unpushed changes", added))
    return findings


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        print("Commit guard: could not read the hook event; not checking.", file=sys.stderr)
        return 0

    tool_input = event.get("tool_input") if isinstance(event, dict) else None
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        return 0
    actions = {match.group(1) for match in GIT_PUBLISH.finditer(command)}
    if not actions:
        return 0

    cwd = Path(event.get("cwd") or os.getcwd())
    top = git(cwd, "rev-parse", "--show-toplevel").strip()
    if not top:
        return 0
    root = Path(top)

    findings: List[str] = []
    if "commit" in actions:
        findings += commit_findings(root)
    if "push" in actions:
        findings += push_findings(root)
    if not findings:
        return 0

    unique = list(dict.fromkeys(findings))
    lines = [f"- {item}" for item in unique[:MAX_REPORTED]]
    if len(unique) > MAX_REPORTED:
        lines.append(f"- and {len(unique) - MAX_REPORTED} more")
    print(
        "Commit guard blocked this git command:\n" + "\n".join(lines)
        + "\nFix these first. Ask the user before overriding this check.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
