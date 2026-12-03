"""Scam scoring: score a message and explain the result."""
from banshee.scoring.detect import detect
from banshee.scoring.models import ScoreResult, Signal, Stage
from banshee.scoring.reason import build_reason
from banshee.scoring.score import compute_score


def score_message(text: str) -> ScoreResult:
    """Score a message from 0 to 10, with the signals and a reason."""
    signals = detect(text)
    score = compute_score(signals)
    return ScoreResult(score, signals, build_reason(score, signals))


__all__ = ["ScoreResult", "Signal", "Stage", "score_message"]
