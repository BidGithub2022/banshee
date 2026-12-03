"""Signal detection. Pure: same text in, same signals out."""
import re
import unicodedata
from typing import Tuple

from banshee.scoring.models import Signal, Stage
from banshee.scoring.rules import RULES

_STAGE_ORDER = {stage: index for index, stage in enumerate(Stage)}
_WHITESPACE = re.compile(r"\s+")


def normalize(text: str) -> str:
    """NFKC, casefold, then collapse whitespace runs to one space."""
    folded = unicodedata.normalize("NFKC", text).casefold()
    return _WHITESPACE.sub(" ", folded).strip()


def detect(text: str) -> Tuple[Signal, ...]:
    """Return fired signals, one per rule, sorted by (stage, rule_id)."""
    normalized = normalize(text)
    signals = []
    for rule in RULES:
        match = rule.pattern.search(normalized)
        if match:
            signals.append(
                Signal(rule.stage, rule.rule_id, match.group(0), rule.weight)
            )
    signals.sort(key=lambda s: (_STAGE_ORDER[s.stage], s.rule_id))
    return tuple(signals)
