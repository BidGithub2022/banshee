# Tech

- Language: Python 3.10+, developed on 3.12. Scoring core uses the standard library only.
- Tests: pytest, with Hypothesis for property-based tests.
- Layout: `src/banshee/` with separate `scoring/`, `adapters/`, and `ui/` packages.
- UI: FastAPI serving a static HTML/CSS/JS page and a JSON API (`ui` extra: fastapi, uvicorn). Halloween styling stays in the UI layer only.
- Secrets live in `.env`, never in code, logs, or commits.
- Validate all external input (messages, files, webhooks) at the boundary.
- Scoring logic must be pure functions so it can be property-tested.
- Add tests with every change to scoring logic.
- Reputation data: SQLite via the standard library, read-only for lookups. Only `adapters/reputation_store.py` knows about SQLite.
- MCP: official `mcp` SDK, pinned, in the `mcp` extra. The server runs over stdio and exposes read-only tools.
