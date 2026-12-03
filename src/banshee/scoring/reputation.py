"""Reputation matching. Pure: compares a message with reported scams.

The reported data comes in as arguments, so this module does no I/O. The
adapters layer fetches it (today from a local SQLite file, later possibly
from a shared scam-report service).

Message matching uses containment: the share of a reported message's word
triples (shingles) that also appear in the new message. Appending text to a
message can only add shingles, so containment and the shared count never
drop and a match never disappears. That keeps the "adding text never lowers
the score" property.
"""
import re
from typing import FrozenSet, Optional, Sequence, Tuple

from banshee.scoring.detect import normalize
from banshee.scoring.models import Signal, Stage

KNOWN_NUMBER_WEIGHT = 4
SIMILAR_MESSAGE_WEIGHT = 3
SHINGLE_SIZE = 3
CONTAINMENT_THRESHOLD = 0.5
MIN_SHARED_SHINGLES = 4  # stops short, generic phrases from matching
EXCERPT_CHARS = 60

_TOKEN = re.compile(r"\w+")

Shingle = Tuple[str, ...]


def shingles(text: str) -> FrozenSet[Shingle]:
    """Overlapping word triples of the normalized text."""
    tokens = _TOKEN.findall(normalize(text))
    return frozenset(
        tuple(tokens[i : i + SHINGLE_SIZE])
        for i in range(len(tokens) - SHINGLE_SIZE + 1)
    )


def containment(reported: FrozenSet[Shingle], message: FrozenSet[Shingle]) -> float:
    """Share of the reported message's shingles found in the new message."""
    if not reported:
        return 0.0
    return len(reported & message) / len(reported)


def similar_messages(
    text: str,
    reported_messages: Sequence[str],
    threshold: float = CONTAINMENT_THRESHOLD,
) -> Tuple[Tuple[int, float], ...]:
    """Return (index, containment) for reported messages that match.

    A match needs containment at or above threshold and at least
    MIN_SHARED_SHINGLES word triples in common.

    Sorted best first, ties broken by index so the output is deterministic.
    """
    message = shingles(text)
    matches = []
    for index, reported in enumerate(reported_messages):
        reported_shingles = shingles(reported)
        shared = len(reported_shingles & message)
        overlap = containment(reported_shingles, message)
        if overlap >= threshold and shared >= MIN_SHARED_SHINGLES:
            matches.append((index, overlap))
    matches.sort(key=lambda match: (-match[1], match[0]))
    return tuple(matches)


def _excerpt(text: str) -> str:
    flat = " ".join(text.split())
    if len(flat) <= EXCERPT_CHARS:
        return flat
    return flat[: EXCERPT_CHARS - 1].rstrip() + "…"


def reputation_signals(
    text: str,
    reported_sender: Optional[str],
    reported_messages: Sequence[str],
) -> Tuple[Signal, ...]:
    """Signals for a reported sender number and the closest reported message.

    reported_sender is the normalized number if the lookup found it, else None.
    """
    signals = []
    if reported_sender:
        signals.append(
            Signal(
                Stage.REPUTATION,
                "reputation.known_number",
                reported_sender,
                KNOWN_NUMBER_WEIGHT,
            )
        )
    matches = similar_messages(text, reported_messages)
    if matches:
        best_index = matches[0][0]
        signals.append(
            Signal(
                Stage.REPUTATION,
                "reputation.similar_message",
                _excerpt(reported_messages[best_index]),
                SIMILAR_MESSAGE_WEIGHT,
            )
        )
    return tuple(signals)
