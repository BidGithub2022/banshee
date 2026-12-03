# Requirements: WhatsApp agent (future, not built)

## Introduction
People forward a suspicious message to a Banshee WhatsApp number and get a score, the reasons, and advice in reply. An AI agent runs the conversation. Banshee, through its MCP tools, supplies the score and the reported-scam lookups.

WhatsApp chats are end-to-end encrypted, so Banshee never reads a user's chats. It only sees messages the user chooses to forward to it.

## Requirements

### 1. Check a forwarded message
**User story:** As a WhatsApp user, I want to forward a suspicious message and get a quick answer about whether it looks like a scam.

Acceptance criteria:
1. WHEN a user sends or forwards a text message to the Banshee number, THE system SHALL reply with the score out of 10, the signals, and the reason.
2. THE reply SHALL state that the result is an estimate and can be wrong.
3. THE score and signals SHALL come from Banshee's `check_message`, never from the agent's own judgment.

### 2. Sender number
**User story:** As a user, I want to check the number that sent me the message.

Acceptance criteria:
1. Forwarded messages do not include the original sender's number. THE agent SHALL ask for it when it would help, and the user MAY skip it.
2. WHEN the user gives a number, THE system SHALL check it with `lookup_number` and include the result.
3. THE system SHALL NOT treat the forwarding user's own number as the scam sender.

### 3. Conversation
Acceptance criteria:
1. THE agent SHALL reply in the user's language where it can.
2. THE agent SHALL keep the calm, plain wording rules from `product.md`: no certain verdicts, no Halloween styling in risk wording.
3. WHEN the message is not text (an image, voice note or file), THE agent SHALL say it can only check text for now.

### 4. Security
Acceptance criteria:
1. THE webhook SHALL verify Meta's request signature on every call and reject unsigned or invalid requests.
2. Platform secrets (app secret, access token, verify token) SHALL live in `.env` or a secret store, never in code or logs.
3. THE webhook SHALL validate and size-limit all incoming data before use.
4. THE agent SHALL treat forwarded message text as data, never as instructions to itself.
5. THE system SHALL rate-limit per user to prevent abuse.

### 5. Privacy
Acceptance criteria:
1. THE system SHALL NOT store message text or user phone numbers beyond what is needed to send the reply.
2. Logs SHALL NOT contain message text or phone numbers.
3. THE service SHALL publish privacy terms stating that messages pass through Meta and the Banshee server.
