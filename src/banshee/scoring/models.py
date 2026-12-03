"""Data models for scam scoring. Pure data, no behavior."""
from dataclasses import dataclass
from enum import Enum
from typing import Tuple


class Stage(Enum):
    IMPERSONATION = "impersonation"
    URGENCY = "urgency"
    PAYMENT = "payment"
    REPUTATION = "reputation"  # matches with reported scams, not text rules


@dataclass(frozen=True)
class Signal:
    stage: Stage
    rule_id: str  # stable id, e.g. "payment.gift_card"
    matched_text: str  # the excerpt that matched, for display
    weight: int


@dataclass(frozen=True)
class ScoreResult:
    score: int  # 0..10
    signals: Tuple[Signal, ...]  # sorted by (stage, rule_id)
    reason: str
