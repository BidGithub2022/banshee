# Design: WhatsApp agent (future, not built)

## Overview
```
User forwards a scam  ->  WhatsApp  ->  Meta webhook  ->  adapters/whatsapp.py
                                                             |
                                                       AI agent (conversation)
                                                             |  MCP tools
                                                             v
                                                       Banshee MCP server
                                                       check_message, lookup_number,
                                                       find_similar_messages
```

## Components
- **Webhook adapter** (`adapters/whatsapp.py`): receives Meta's webhook calls, verifies the signature, extracts the text and the user's WhatsApp ID, and sends replies through Meta's API. It contains no scoring logic.
- **Agent**: an AI model that runs the conversation, asks for the sender number when useful, and phrases the reply. It gets every score and lookup from the Banshee MCP tools.
- **Banshee MCP server**: unchanged from the scam-reputation spec. For a hosted service it would move from stdio to an authenticated HTTP transport.
- **Reputation data**: the local SQLite file is replaced by a shared scam-report service behind `reputation_store.py`.

## Why an agent plus Banshee
The agent handles natural conversation and languages. Banshee keeps the verdict explainable, deterministic and tested. Splitting the work this way keeps the agent from inventing a score.

## Reply shape
1. Score and band, for example "Score 9 of 10: several signs often seen in scams."
2. Each signal in plain words.
3. One clear next step, for example "Don't send money. Call your bank using the number on your card."
4. "This is an automated estimate and can be wrong."

## Security
- Verify Meta's signature header on every webhook request, using the app secret from `.env`.
- Check that each request is for the expected business number.
- Bound the body size and validate it with the existing `sanitize_message`.
- Rate-limit per user ID.
- Don't log bodies, message text or phone numbers.

## Open questions (verify before building)
- Meta's current business-verification steps, message pricing, and reply-window rules.
- Hosting, uptime and cost for a public webhook.
- Which agent framework and model to use, and its MCP support.
- Non-English text rules. The agent can translate, but the rules are English only.
- Whether to support screenshots, which needs image text extraction.
- Abuse handling: users trying to make the agent say a scam is safe.
