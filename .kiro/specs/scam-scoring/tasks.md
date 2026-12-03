# Tasks: Scam scoring

Each task lists the requirements it covers. Tests ship with the code they cover.

- [x] 1. Project skeleton
  - Create `src/banshee/` with `scoring/`, `adapters/`, `ui/` packages and a `tests/scoring/` folder.
  - Add `pyproject.toml` (Python 3.9+, `src` layout, pytest and hypothesis as dev dependencies).
  - Confirm `pytest` runs with zero tests collected without error.

- [x] 2. Data models (`scoring/models.py`)
  - Add `Stage`, `Signal`, `ScoreResult` as frozen dataclasses.
  - _Requirements: 1.2_

- [x] 3. Rule table (`scoring/rules.py`)
  - Add the initial rules from the design with stage, id, compiled pattern, weight.
  - Test: every rule id is unique, weights are non-negative integers, patterns compile.
  - _Requirements: 2.1, 2.2, 2.3_

- [x] 4. Detection (`scoring/detect.py`)
  - Normalize text (NFKC, casefold, collapse whitespace).
  - Return signals sorted by `(stage, rule_id)`, each rule firing at most once.
  - Tests: one example per rule, mixed case, Unicode look-alikes, empty and whitespace-only input.
  - _Requirements: 2.1, 2.2, 2.3, 3.1_

- [ ] 5. Scoring (`scoring/score.py`)
  - Implement the capped per-stage sum and the clamp to 10.
  - Property tests (Hypothesis):
    - score is an `int` in 0..10 for any text
    - `score(t + " " + p) >= score(t)` for any text `t` and trigger phrase `p`
    - identical input gives identical output
  - _Requirements: 1.1, 3.1, 3.2, 3.3_

- [ ] 6. Reason text (`scoring/reason.py`)
  - Implement the four score bands and the closing uncertainty sentence.
  - Tests: each band, stage names listed in order, uncertainty wording always present, no Halloween terms.
  - _Requirements: 1.3_

- [ ] 7. Public entry point
  - Add `score_message(text) -> ScoreResult` in `scoring/__init__.py` that combines detect, score, reason.
  - Test: end-to-end examples for an empty message, a one-stage message and an all-stages message.
  - _Requirements: 1.1, 1.2, 1.3_

- [ ] 8. Input adapter (`adapters/`)
  - Validate type, length (10,000 chars), and strip control characters other than newline and tab.
  - Add a small CLI that reads a message from an argument or stdin and prints the result.
  - Tests: non-string rejected, oversize rejected, control characters stripped.

- [ ] 9. Docs and wrap-up
  - Update the README with usage and the heuristic-limits note.
  - Run the full suite and confirm the hooks' expectations (tests pass, no secrets).
