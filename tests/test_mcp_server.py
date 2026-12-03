"""MCP server tests, run in-process with the SDK's client."""
import json

import anyio
import pytest

pytest.importorskip("mcp")

from mcp import Client  # noqa: E402

from banshee.adapters.mcp_server import server  # noqa: E402


def call(name, args):
    async def run():
        async with Client(server) as client:
            return await client.call_tool(name, args)
    return anyio.run(run)


def body(result):
    assert not result.is_error, result.content
    if result.structured_content is not None:
        return result.structured_content
    return json.loads(result.content[0].text)


def test_tools_listed_and_read_only():
    async def run():
        async with Client(server) as client:
            return await client.list_tools()
    tools = anyio.run(run).tools
    assert {t.name for t in tools} == {"lookup_number", "find_similar_messages", "check_message"}
    assert all(t.annotations.read_only_hint for t in tools)


def test_lookup_number_reported(demo_db):
    data = body(call("lookup_number", {"number": "(202) 555-0143"}))
    assert data["reported"] is True and data["label"] == "Family emergency extortion"


def test_lookup_number_not_listed_is_not_called_safe(demo_db):
    data = body(call("lookup_number", {"number": "+1 202 555 0199"}))
    assert data["reported"] is False
    assert "does not mean the number is safe" in data["note"]


def test_lookup_number_invalid_is_error(demo_db):
    assert call("lookup_number", {"number": "drop table"}).is_error


def test_lookup_without_database_is_error():
    result = call("lookup_number", {"number": "+12025550143"})
    assert result.is_error
    assert "banshee.adapters.seed" in result.content[0].text


def test_find_similar_messages(demo_db):
    text = "Your parcel is held at customs. Pay the release fee of $45 within 24 hours."
    matches = body(call("find_similar_messages", {"message": text}))["matches"]
    assert [m["label"] for m in matches] == ["Parcel customs fee"]
    assert 0.5 <= matches[0]["overlap"] <= 1


def test_find_similar_messages_accepts_out_of_range_limits(demo_db):
    text = "Your parcel is held at customs. Pay the release fee of $45 within 24 hours."
    for limit in (0, -5, 1000):
        assert len(body(call("find_similar_messages", {"message": text, "limit": limit}))["matches"]) == 1


def test_check_message_matches_cli_and_api(demo_db):
    data = body(call("check_message", {"message": "send 10000$ soon otherwise your family will be in danger", "sender": "+12025550143"}))
    assert data["score"] == 10
    assert {s["stage"] for s in data["signals"]} == {"urgency", "payment", "reputation"}


def test_check_message_works_without_sender_or_database():
    assert body(call("check_message", {"message": "Send a gift card"}))["score"] == 4
