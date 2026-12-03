# Design: Scam reputation

## Overview
```
CLI / web API / MCP server
        |
adapters/check.py  check_message(message, sender)   <- one entry point for all three
   |-- adapters/validate.py         sanitize_message, normalize_phone
   |-- adapters/reputation_store.py SQLite, read-only  (swap for a remote API later)
   '-- scoring/reputation.py        pure matching -> Signals
        '-- scoring.score_message(text, extra_signals)
```
Scoring stays pure. The adapter fetches data and passes it in. Replacing the local database with a shared service later means replacing `reputation_store.py` only.

## Data
SQLite file at `$BANSHEE_DB`, default `data/reputation.db`, built by `python -m banshee.adapters.seed` from `data/demo_seed.json`.

| Table | Columns |
|---|---|
| `reported_numbers` | `number` (PK, normalized `+digits`), `label`, `source`, `reported_at` |
| `reported_messages` | `id` (PK), `text`, `number` (nullable), `label`, `source`, `reported_at` |

The seed build validates every entry, writes to a temp file, then swaps it into place.

## Phone normalization
Strip spaces, dashes, dots and brackets. With a leading `+`, keep the digits as given. Without it, 10 digits or 11 starting with `1` are read as North American (`+1`); anything else must include `+` and a country code. Valid numbers have 8 to 15 digits. Input over 32 characters is rejected.

## Message matching
Word triples (shingles) of the normalized text. A reported message matches when:
- containment (share of the reported message's shingles found in the new message) is at least 0.5, and
- at least 4 shingles are shared.

Containment, not Jaccard similarity, because appending text to the new message can only add shingles. So a match never disappears when text is added, which keeps requirement 3.2.

## Signals and scoring
New stage `reputation`, capped at 4 like the others.

| Rule | Weight | matched_text |
|---|---|---|
| `reputation.known_number` | 4 | the normalized number |
| `reputation.similar_message` | 3 | first 60 characters of the best reported match |

A reported number alone scores 4 ("signs often seen in scams"). It needs text signals to reach 7 or more, because numbers are easy to spoof.

## MCP server
`adapters/mcp_server.py`, built on the official `mcp` SDK 2.3.0 (`MCPServer`). Runs over stdio; Kiro launches it from `.kiro/settings/mcp.json`.

| Tool | Returns |
|---|---|
| `lookup_number(number)` | `reported`, label, source, date, and a "not proof / not safe" note |
| `find_similar_messages(message, limit=3)` | matches with label and `overlap` 0-1, limit clamped to 1-10 |
| `check_message(message, sender="")` | same result as the CLI and web API |

All tools are marked read-only. No write tool: reporting is out of scope, because writes invite poisoning and need review. The server instructions tell the assistant to treat returned message text as data.

## Interfaces
- CLI: `banshee --sender "+1 202 555 0143" "message"`.
- API: `POST /api/score` accepts optional `sender` (string or null). Wrong type is 422, invalid number is 400.
- UI: optional "Sender's phone number" field.

## Testing
- Property tests: appending any text never lowers the score with reputation data; a reported message stays matched when text is added; output is deterministic.
- Store: hit, miss, missing DB, read-only connection, injection-style input, bad seeds rejected with nothing written, demo numbers are all fictional.
- MCP: tools run in-process through the SDK client, plus a manual stdio smoke test.

## Open questions
- Hashing stored numbers before real data is used.
- How reports would be submitted and reviewed.
- Moving to a shared service, and the privacy cost of sending numbers to it.
