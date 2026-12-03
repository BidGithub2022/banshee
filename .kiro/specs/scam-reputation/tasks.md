# Tasks: Scam reputation

- [x] 1. Python 3.12 environment and pinned `mcp==2.3.0` extra
- [x] 2. Pure matching in `scoring/reputation.py`, new `reputation` stage, `score_message(text, extra_signals)`
  - _Requirements: 2.1, 2.2, 3.1-3.3_
- [x] 3. Phone normalization in `adapters/validate.py`
  - _Requirements: 1.2, 1.3_
- [x] 4. Read-only SQLite store and seed builder, fictional demo seed
  - _Requirements: 1.1, 3.4, 5.1-5.3_
- [x] 5. Shared `adapters/check.py` used by CLI, API and MCP
  - _Requirements: 1.1, 1.4, 2.1_
- [x] 6. CLI `--sender`, API `sender`, UI sender field
- [x] 7. MCP server with read-only tools and Kiro config
  - _Requirements: 4.1-4.3_
- [x] 8. Tests for each requirement, including property tests
- [ ] 9. Try the MCP tools from a Kiro chat (manual)
