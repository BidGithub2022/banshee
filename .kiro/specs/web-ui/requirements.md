# Requirements: Web UI

## Introduction
A web page where a recipient pastes a message and sees the risk score, the signals, and the reason. A small JSON API serves the page and reuses the scoring module.

## Requirements

### 1. Check a message in the browser
**User story:** As a recipient, I want to paste a message and see how risky it looks.

Acceptance criteria:
1. WHEN the user submits a message, THE page SHALL show the score out of 10, the signals that raised it, and the reason.
2. THE page SHALL show that the result is an estimate and can be wrong.
3. WHEN the message is empty, THE page SHALL show a score of 0 and the zero-score reason.
4. WHEN the request fails or the input is rejected, THE page SHALL show a plain-language error and keep the user's text.

### 2. Scoring API
Acceptance criteria:
1. THE API SHALL accept `POST /api/score` with JSON `{"message": "<text>"}`.
2. WHEN the message is valid, THE API SHALL return 200 with `score`, `signals` (stage, matched_text, weight), and `reason`.
3. WHEN the message is not text or is over 10,000 characters, THE API SHALL return 4xx with a plain-language `error`.
4. THE API SHALL return the same body for the same input.

### 3. Safety and privacy
Acceptance criteria:
1. THE page SHALL render user-supplied text, including matched excerpts, as plain text and never as HTML.
2. THE server SHALL NOT log or store message text.
3. THE API SHALL validate input through the existing adapter validation before scoring.

### 4. Presentation
Acceptance criteria:
1. Halloween styling SHALL appear in the UI only. Risk wording SHALL come unchanged from the scoring module.
2. THE page SHALL not rely on color alone to convey the risk level.
3. THE page SHALL be usable by keyboard and with a screen reader (labeled input, labeled button, result announced).
