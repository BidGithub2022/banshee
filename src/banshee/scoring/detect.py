"""Signal detection. Pure: same text in, same signals out."""
import re
import unicodedata
from typing import Tuple

from banshee.scoring.models import Signal, Stage
from banshee.scoring.rules import RULES

_STAGE_ORDER = {stage: index for index, stage in enumerate(Stage)}
_WHITESPACE = re.compile(r"\s+")


def signal_sort_key(signal: Signal) -> Tuple[int, str]:
    """Stable output order: by stage, then rule id."""
    return (_STAGE_ORDER[signal.stage], signal.rule_id)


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
    signals.sort(key=signal_sort_key)
    return tuple(signals)
