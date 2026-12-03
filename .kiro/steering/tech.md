# Tech

- Stack: decide in the first spec, then record it here.
- Secrets live in `.env`, never in code, logs, or commits.
- Validate all external input (messages, files, webhooks) at the boundary.
- Scoring logic must be pure functions so it can be property-tested.
- Add tests with every change to scoring logic.
