"""Score computation. Pure: a capped sum of rule weights."""
from typing import Iterable

from banshee.scoring.models import Signal, Stage

MAX_SCORE = 10
STAGE_CAP = 4


def compute_score(signals: Iterable[Signal]) -> int:
    """Sum weights per stage (capped at STAGE_CAP), then sum stages, capped at 10.

    Weights are non-negative, and sum and min are monotone, so adding a
    signal never lowers the result.
    """
    per_stage = {stage: 0 for stage in Stage}
    for signal in signals:
        per_stage[signal.stage] += signal.weight
    total = sum(min(STAGE_CAP, points) for points in per_stage.values())
    return max(0, min(MAX_SCORE, total))
