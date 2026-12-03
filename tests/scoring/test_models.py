import dataclasses

import pytest

from banshee.scoring.models import ScoreResult, Signal, Stage


def test_models_are_frozen():
    signal = Signal(Stage.PAYMENT, "payment.gift_card", "gift card", 4)
    with pytest.raises(dataclasses.FrozenInstanceError):
        signal.weight = 0
    result = ScoreResult(4, (signal,), "reason")
    with pytest.raises(dataclasses.FrozenInstanceError):
        result.score = 0


def test_stage_values():
    assert [s.value for s in Stage] == ["impersonation", "urgency", "payment", "reputation"]
