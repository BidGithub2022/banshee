# Requirements: Scam reputation

## Introduction
Check a message's sender number and text against a database of reported scams, and raise the score on a match. For the demo the database is a local SQLite file with fictional sample data. It stands in for a future shared scam-report service. AI assistants such as Kiro can query the same data through an MCP server.

## Requirements

### 1. Reported sender number
**User story:** As a recipient, I want to know if the number that messaged me has been reported as a scam.

Acceptance criteria:
1. WHEN a sender number is given and it is in the database, THE system SHALL add a reputation signal.
2. THE system SHALL accept common formats (spaces, dashes, dots, brackets, leading +) and normalize them before lookup.
3. WHEN the sender number is invalid, THE system SHALL reject it with a plain-language error.
4. WHEN the number is not listed, THE system SHALL add no signal and SHALL NOT say the number is safe.

### 2. Similar reported message
**User story:** As a recipient, I want to know if my message closely matches one already reported.

Acceptance criteria:
1. WHEN a message closely matches a reported message, THE system SHALL add a reputation signal showing an excerpt of the reported message.
2. Short or generic overlaps SHALL NOT count as a match.

### 3. Scoring properties still hold
Acceptance criteria:
1. Reputation signals SHALL only add to the score, and the score SHALL stay within 0 to 10.
2. Appending text to a message SHALL NOT remove a match or lower the score.
3. Identical input and data SHALL produce identical output.
4. WHEN the database is missing, scoring SHALL still work using text rules only.

### 4. Assistant access (MCP)
Acceptance criteria:
1. AN MCP server SHALL offer read-only tools to look up a number, find similar reported messages, and score a message.
2. THE MCP server SHALL run locally over stdio and open no network port.
3. Tool results SHALL include wording that a match is not proof and no match does not mean safe.

### 5. Data safety
Acceptance criteria:
1. Demo data SHALL use only phone numbers from ranges reserved for fiction.
2. Lookups SHALL open the database read-only and use parameterized queries.
3. THE generated database file SHALL NOT be committed. The seed file SHALL be.
4. Messages users check SHALL NOT be stored.
