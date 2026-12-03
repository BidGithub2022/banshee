# Tasks: Web UI

- [x] 1. Dependencies
  - Add the `ui` optional group (fastapi, uvicorn) and httpx to `dev` in `pyproject.toml`. Install and confirm tests still pass.

- [x] 2. API (`ui/app.py`)
  - Add `POST /api/score` using `sanitize_message` and `score_message`.
  - Add exception handlers so every error returns `{"error": ...}`, and a body size limit.
  - Tests in `tests/ui/test_api.py` for each case in the design.
  - _Requirements: 2.1-2.4, 3.2, 3.3_

- [x] 3. Page structure (`static/index.html`, `static/app.js`)
  - Labeled textarea and button, `aria-live` result region, error display that keeps the user's text.
  - Render only with `textContent`. Serve the page at `GET /`.
  - Tests: page serves, labeled controls exist, `app.js` has no `innerHTML`.
  - _Requirements: 1.1-1.4, 3.1, 4.2, 4.3_

- [x] 4. Styling (`static/style.css`)
  - Halloween theme, score bar with text label and band name, visible focus states, readable contrast.
  - _Requirements: 4.1, 4.2_

- [ ] 5. Wrap-up
  - Update the README with run instructions and a UI note.
  - Record the UI stack in `.kiro/steering/tech.md` (done with this spec).
  - Manual keyboard and screen-reader check (not yet done by a person). Run the full test suite (done).
