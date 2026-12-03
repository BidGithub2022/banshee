# Requirements: Scam scoring

## Introduction
Score a message for social-engineering risk and explain the result.

## Requirements

### 1. Score a message
**User story:** As a recipient, I want a risk score for a message so I know whether to trust it.

Acceptance criteria:
1. WHEN a message is submitted, THE system SHALL return a score from 0 to 10.
2. THE system SHALL list each signal that contributed to the score.
3. THE system SHALL return a plain-language reason for the score.

### 2. Detect scam stages
**User story:** As a recipient, I want impersonation, urgency, and payment requests flagged.

Acceptance criteria:
1. WHEN a message claims an authority identity, THE system SHALL record an impersonation signal.
2. WHEN a message applies time pressure, THE system SHALL record an urgency signal.
3. WHEN a message asks for payment, gift cards, or crypto, THE system SHALL record a payment signal.

### 3. Scoring properties
Acceptance criteria:
1. THE score SHALL stay within 0 to 10 for any input, including empty text.
2. Adding a signal to a message SHALL NOT lower its score.
3. Identical input SHALL produce identical output.
