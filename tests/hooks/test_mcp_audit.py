import json

from hookutil import run_script


def test_logs_tool_name_but_never_inputs(tmp_path):
    event = {
        "hook_event_name": "PostToolUse",
        "cwd": str(tmp_path),
        "session_id": "s-1",
        "tool_name": "mcp_banshee_lookup_number",
        "tool_input": {"number": "+12025550143", "message": "secret text"},
    }
    assert run_script("mcp_audit.py", event, tmp_path).returncode == 0
    log = (tmp_path / "logs" / "mcp-audit.jsonl").read_text()
    entry = json.loads(log.splitlines()[0])
    assert set(entry) == {"time", "tool", "session"}
    assert entry["tool"] == "mcp_banshee_lookup_number"
    assert "+12025550143" not in log and "secret text" not in log


def test_appends_one_line_per_call(tmp_path):
    event = {"cwd": str(tmp_path), "tool_name": "mcp_banshee_check_message"}
    for _ in range(3):
        run_script("mcp_audit.py", event, tmp_path)
    assert len((tmp_path / "logs" / "mcp-audit.jsonl").read_text().splitlines()) == 3


def test_bad_input_never_fails(tmp_path):
    for payload in ["not json", "[1, 2]"]:
        assert run_script("mcp_audit.py", payload, tmp_path).returncode == 0
    assert not (tmp_path / "logs").exists()
