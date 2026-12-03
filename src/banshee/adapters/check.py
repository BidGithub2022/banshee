"""One entry point for every adapter: validate, look up reputation, score.

The CLI, the web API and the MCP server all call check_message, so they
always agree on the result for the same input.
"""
from typing import Optional

from banshee.adapters.reputation_store import ReputationStore
from banshee.adapters.validate import normalize_phone, sanitize_message
from banshee.scoring import ScoreResult, score_message
from banshee.scoring.reputation import reputation_signals


def check_message(
    message: object,
    sender: object = None,
    store: Optional[ReputationStore] = None,
) -> ScoreResult:
    """Score a message, adding reputation signals for a reported sender or text.

    sender is optional; None or blank means no number was given. Raises
    InputError for invalid input.
    """
    text = sanitize_message(message)
    number = None
    if sender is not None and not (isinstance(sender, str) and not sender.strip()):
        number = normalize_phone(sender)

    store = store if store is not None else ReputationStore.from_env()
    reported = store.find_number(number) if number else None
    reported_texts = [m.text for m in store.reported_messages()]
    extra = reputation_signals(text, reported.number if reported else None, reported_texts)
    return score_message(text, extra)


def result_to_dict(result: ScoreResult) -> dict:
    return {
        "score": result.score,
        "signals": [
            {"stage": s.stage.value, "matched_text": s.matched_text, "weight": s.weight}
            for s in result.signals
        ],
        "reason": result.reason,
    }
