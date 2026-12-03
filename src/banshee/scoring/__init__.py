"""Scam scoring: score a message and explain the result."""
from typing import Iterable

from banshee.scoring.detect import detect, signal_sort_key
from banshee.scoring.models import ScoreResult, Signal, Stage
from banshee.scoring.reason import build_reason
from banshee.scoring.score import compute_score


def score_message(text: str, extra_signals: Iterable[Signal] = ()) -> ScoreResult:
    """Score a message from 0 to 10, with the signals and a reason.

    extra_signals come from adapters, such as reputation lookups. Weights are
    non-negative, so they can only raise the score.
    """
    signals = tuple(sorted(detect(text) + tuple(extra_signals), key=signal_sort_key))
    score = compute_score(signals)
    return ScoreResult(score, signals, build_reason(score, signals))


__all__ = ["ScoreResult", "Signal", "Stage", "score_message"]
