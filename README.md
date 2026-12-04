# Banshee

> Real ghosts hide behind fake badges.

Banshee reads a suspicious message, explains the scam tactics in plain words, and warns you before you send money.

Built with Kiro for Kiroween 2026. The story behind it and how it was built are in [SUBMISSION.md](SUBMISSION.md).

Category: **Frankenstein**. Banshee stitches together text rules, a SQLite scam-report database, a web UI, an MCP server, agent hooks and an AI agent into one app.

## Status

Scoring core, command-line tool, web UI, local scam database and MCP server work. Work started after Oct 30, 2026. See `.kiro/specs/` for the plan.

## Setup

Python 3.10+ (developed on 3.12).

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e '.[dev,ui,mcp]'
banshee-seed      # build data/reputation.db from data/demo_seed.json
pytest
```

## Usage
```
banshee "Your account will be suspended. Pay with a gift card within 24 hours."
echo "Hello, lunch tomorrow?" | banshee
```
Output shows a score from 0 to 10, the signals that raised it, and a plain-language reason. Messages over 10,000 characters are rejected.

### Web UI
```
uvicorn banshee.ui.app:app
```
Open http://127.0.0.1:8000. The page posts to `POST /api/score` with `{"message": "..."}`. Message text is not logged or stored.

### Sender number and reported scams
```
banshee --sender "+1 202 555 0143" "Grandma, it's me. Please call me back."
```
The sender number and the message are checked against `data/reputation.db`. A reported number adds up to 4 points, and a close match with a reported message adds 3. The demo data in `data/demo_seed.json` is invented, and every phone number is from a range reserved for fiction.

### MCP server
Copy `.kiro/settings/mcp.example.json` to `.kiro/settings/mcp.json` and replace `/ABSOLUTE/PATH/TO/banshee` with where you cloned the repo. The real file is gitignored because it holds local paths. Kiro then starts a local MCP server named `banshee` over stdio. It offers read-only tools: `lookup_number`, `find_similar_messages` and `check_message`.

## Scam-analyst agent
`.kiro/agents/scam-analyst.md` is a Kiro custom agent that checks a batch of messages with the Banshee MCP tools and writes a ranked report. It can read files and call the three Banshee tools. It can write only to `reports/`, which is gitignored. It has no shell or web access. Every score comes from the tools, and the agent treats message text as data, so instructions hidden in a message are reported, not followed.

To try it, set up the MCP server first (see above). Then pick `scam-analyst` in the agent picker at the top of the Kiro chat pane and ask:
```
Check the messages in examples/demo-batch.json.
```
The demo batch has a family threat, a parcel scam, a "Hi mum" message, a fake tax office, two honest messages, a message that tells the checker to call it safe, and one invalid sender number.

## Agent hooks
Kiro runs these hooks from `.kiro/hooks/`. Command hooks call small scripts in `.kiro/hooks/scripts/`, which have their own tests in `tests/hooks/`.

| Hook | Trigger | What it does |
|---|---|---|
| Commit guard | Before a shell command | Blocks `git commit` or `git push` that would publish secret-like strings, `.env` or database files, home-directory paths, or a machine-local commit identity. |
| Tests on finish | Agent finishes a turn | Set up to run the full test suite and report failures. |
| MCP audit log | After a `banshee` MCP tool runs | Appends the tool name and time to `logs/mcp-audit.jsonl`. It never logs inputs or results. |
| Secret check | File saved | Asks the agent to check the file for hard-coded keys, tokens or phone numbers. |
| Run tests on scoring change | Scoring file saved | Asks the agent to run the relevant tests and update property tests. |

## Roadmap: WhatsApp agent
Banshee is built to be the trusted scam check behind AI agents. Every point in a score traces to a named rule or a match with reported scams, so an agent can explain its warning instead of just giving a verdict. Agents connect through the MCP server. Today that works in Kiro.

Next: a WhatsApp agent that people can forward suspicious messages to. The agent handles the conversation in the user's language and calls Banshee's MCP tools for the score and the reported-scam lookups.

```
User forwards a scam  ->  WhatsApp  ->  Meta webhook  ->  WhatsApp agent
                                                             |  MCP tools
                                                             v
                                                       Banshee: score, signals,
                                                       reported-scam lookups
```

Not built yet. The plan and its open questions are in `.kiro/specs/whatsapp-agent/`. Unlike the local version, a WhatsApp version would pass messages through Meta and a Banshee server, so it needs its own privacy terms.

## Limits
Banshee matches English phrases against a fixed rule list. It will miss new wording and can flag honest messages. The demo scam database is small and invented. A number not being listed does not mean it is safe. Treat the score as an estimate, not a verdict.

## License

Copyright (C) 2026 BidGithub2022.

Banshee is licensed under the GNU Affero General Public License v3.0 only (AGPL-3.0-only). See [LICENSE](LICENSE). If you change Banshee and distribute it, or offer it as an online service, you must publish your version's source code under the same license.

Versions up to and including commit `3d261fc` were released under the MIT License, and those copies remain under MIT.
