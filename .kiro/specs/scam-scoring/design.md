# Design: Scam scoring

## Overview
A pure function takes message text and returns a score from 0 to 10, the signals that raised it, and a plain-language reason. Detection is rule-based (phrase patterns). The score is a capped sum of rule weights, so adding a signal can never lower it.

Output is a heuristic estimate. The reason text must say so and never present a verdict as certain.

## Module layout
```
src/banshee/
  scoring/
    models.py     # Signal, ScoreResult (frozen dataclasses)
    rules.py      # Rule table: stage, id, pattern, weight, description
    detect.py     # detect(text) -> tuple[Signal, ...]
    score.py      # score_message(text) -> ScoreResult
    reason.py     # build_reason(score, signals) -> str
  adapters/       # Input validation and I/O (CLI, file, later webhook)
  ui/             # Presentation only (decided in a later spec)
tests/
  scoring/
```
`scoring/` imports nothing from `adapters/` or `ui/`. It uses only the standard library.

## Data model
```python
class Stage(Enum):
    IMPERSONATION = "impersonation"
    URGENCY = "urgency"
    PAYMENT = "payment"

@dataclass(frozen=True)
class Signal:
    stage: Stage
    rule_id: str        # stable id, e.g. "payment.gift_card"
    matched_text: str   # the excerpt that matched, for display
    weight: int

@dataclass(frozen=True)
class ScoreResult:
    score: int                  # 0..10
    signals: tuple[Signal, ...] # sorted by (stage, rule_id)
    reason: str
```

## Detection
1. Normalize: Unicode NFKC, then `casefold()`. Collapse runs of whitespace to one space.
2. For each rule in `rules.py`, search the normalized text with a precompiled regex. A rule fires at most once per message. It records the first match.
3. Return signals sorted by `(stage, rule_id)` so output order is stable.

Rules are plain data. Patterns contain no negation or lookbehind for "not", so appending text to a message can only add matches. This is what makes the monotonic property testable.

Initial rule set (weights are integers):

| Stage | Rule id | Example triggers | Weight |
|---|---|---|---|
| impersonation | `impersonation.bank` | "your bank", "security team" | 2 |
| impersonation | `impersonation.government` | "IRS", "police", "social security" | 3 |
| impersonation | `impersonation.tech_support` | "microsoft support", "apple support" | 3 |
| urgency | `urgency.deadline` | "within 24 hours", "immediately", "final notice" | 2 |
| urgency | `urgency.threat` | "account will be closed", "arrest", "suspended" | 3 |
| payment | `payment.gift_card` | "gift card", "itunes card" | 4 |
| payment | `payment.crypto` | "bitcoin", "crypto", "usdt" | 4 |
| payment | `payment.wire` | "wire transfer", "western union" | 3 |

Exact phrase lists live in `rules.py` and are expected to grow. Weights are tunable without touching logic.

## Scoring
```
stage_points[s] = min(STAGE_CAP, sum(weight of fired rules in stage s))
score = min(10, sum(stage_points))
```
`STAGE_CAP = 4`. Three stages can reach 12, so the final clamp to 10 applies. A message that shows all three stages scores 10. A message with a single stage scores at most 4.

Properties this guarantees:
- Weights are non-negative integers, and `min` and sum are monotone, so adding a fired rule never lowers the score.
- The score is an `int` clamped to `[0, 10]`. Empty text fires no rules and scores 0.
- No randomness, clock, or I/O is used, so identical input gives identical output.

## Reason text
`build_reason` picks a band from the score and lists the stages that fired, in the order impersonation, urgency, payment.

| Score | Wording (calm, uncertain) |
|---|---|
| 0 | "No common scam signals were found. This does not guarantee the message is safe." |
| 1-3 | "This message shows a weak sign of a scam: {stages}. Treat it with some care." |
| 4-6 | "This message shows signs often seen in scams: {stages}. Verify the sender through a channel you trust." |
| 7-10 | "This message shows several signs often seen in scams: {stages}. It is likely worth treating as a scam. Do not send money or share codes until you have verified it." |

Every reason ends with: "This is an automated estimate and can be wrong." No Halloween wording in any reason.

## Input boundary
`score_message(text: str)` assumes a `str`. The adapter layer validates before calling it:
- Reject non-`str` input with a clear error.
- Reject text over 10,000 characters (limit set in adapter config). This bounds regex work.
- Strip NUL and other control characters except newline and tab.

## Requirement mapping
| Requirement | Covered by |
|---|---|
| 1.1 score 0-10 | `score_message`, clamp in `score.py` |
| 1.2 list signals | `ScoreResult.signals` |
| 1.3 plain-language reason | `reason.py` |
| 2.1-2.3 stage signals | rule table, one stage per signal |
| 3.1 bounded, empty OK | clamp, empty text test |
| 3.2 monotonic | non-negative weights, no negation in patterns |
| 3.3 deterministic | pure functions, sorted output |

## Testing
- Hypothesis: for any text, `0 <= score <= 10` and `score` is an `int`.
- Hypothesis: for any text `t` and any trigger phrase `p`, `score(t + " " + p) >= score(t)`.
- Hypothesis: `score_message(t) == score_message(t)`.
- Example tests: one per rule, plus empty string, whitespace only, mixed case, and Unicode look-alike forms handled by NFKC.
- Reason tests: each band contains the uncertainty wording and no Halloween terms.

## Open questions
- Phrase lists are English only. Other languages are out of scope for now.
- Rule-based detection will miss novel wording and flag some honest messages. The reason text reflects this.
- Whether URL or phone-number signals belong in this spec or a later one.
