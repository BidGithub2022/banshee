"""Kiro PostToolUse hook for the banshee MCP server: append one audit line.

Records when a Banshee tool ran, which tool, and the session. It never records
tool inputs or results, because those hold message text and phone numbers.
It always exits 0 so logging can never interrupt the agent.
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path("logs") / "mcp-audit.jsonl"


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(event, dict):
        return 0
    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tool": str(event.get("tool_name", "unknown"))[:100],
        "session": str(event.get("session_id", ""))[:100],
    }
    try:
        log = Path(event.get("cwd") or os.getcwd()) / LOG_PATH
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
