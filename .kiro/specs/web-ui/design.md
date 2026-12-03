# Design: Web UI

## Overview
FastAPI serves one static page and one JSON endpoint. The page calls the endpoint with `fetch` and renders the result. No database, no sessions, no stored data.

## Layout
```
src/banshee/ui/
  app.py          # FastAPI app: GET /, POST /api/score
  static/
    index.html
    style.css     # Halloween styling lives here only
    app.js
tests/ui/
  test_api.py
```
`ui/` imports from `scoring/` and `adapters/validate.py`. `scoring/` never imports from `ui/`.

## API
`POST /api/score`, request `{"message": str}`.

Success, 200:
```json
{
  "score": 7,
  "signals": [{"stage": "payment", "matched_text": "gift card", "weight": 4}],
  "reason": "..."
}
```
Error, 400 or 422: `{"error": "Message is too long (limit 10000 characters)."}`

Handling:
- A request-body validation failure (wrong type or missing field) returns 422 with the same `{"error": ...}` shape, through a custom exception handler that replaces FastAPI's default detail list.
- `sanitize_message` raises `InputError`, mapped to 400.
- Request body size is limited at the app level to a bit over the message limit so oversize bodies are rejected before parsing.
- No access logging of bodies. Uvicorn runs with its default access log, which records only method, path, and status.

## Page behavior
- One labeled textarea, one button, one result region with `aria-live="polite"`.
- On submit: disable the button, `POST`, then render.
- Render with `textContent` and DOM nodes only. Never `innerHTML` with response data, because `matched_text` echoes user input.
- Risk level shows as text ("Score 7 of 10") plus a bar and a band label such as "Weak signs", "Some signs", "Several signs". Color is extra, not the only cue.
- The estimate notice is always visible near the result. The reason text already ends with it.

## Styling
Dark purple and orange palette, a ghost or bat motif in the header, and a spooky heading font with a plain system font for body and results. All of it sits in `style.css` and the header markup. Result wording is never altered.

## Dependencies
Optional group `ui` in `pyproject.toml`: `fastapi`, `uvicorn`. The `dev` group gains `httpx` for FastAPI's `TestClient`. The scoring core stays dependency-free.

## Run
```
pip install -e '.[dev,ui]'
uvicorn banshee.ui.app:app
```
Binds to 127.0.0.1 by default. No CORS: the page and API share an origin.

## Requirement mapping
| Requirement | Covered by |
|---|---|
| 1.1-1.4 | `index.html`, `app.js`, error handler |
| 2.1-2.4 | `POST /api/score`, exception handlers |
| 3.1 | `textContent` rendering |
| 3.2 | no logging or persistence of bodies |
| 3.3 | `sanitize_message` call in the endpoint |
| 4.1-4.3 | `style.css`, HTML semantics, `aria-live` |

## Testing
- API tests with `TestClient`: valid message, empty message, wrong type, missing field, oversize, control characters, determinism.
- Test that an HTML-looking message (`<script>`) comes back as plain data in JSON and that `app.js` contains no `innerHTML`.
- Test that the root page serves and contains the labeled textarea and button.
- Manual check: keyboard-only use and a screen-reader pass.

## Open questions
- Hosting and deployment for the hackathon demo.
- Hackathon category, which may influence the visual theme.
