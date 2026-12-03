"""Plain-language reason text. Calm and uncertain, never a certain verdict."""
from typing import Iterable

from banshee.scoring.models import Signal, Stage

_STAGE_LABELS = {
    Stage.IMPERSONATION: "pretending to be a trusted organization",
    Stage.URGENCY: "pressure to act quickly",
    Stage.PAYMENT: "a request for money or payment",
    Stage.REPUTATION: "a match with scams reported in the local database",
}

DISCLAIMER = "This is an automated estimate and can be wrong."


def _join(items) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def build_reason(score: int, signals: Iterable[Signal]) -> str:
    fired = {s.stage for s in signals}
    labels = [_STAGE_LABELS[stage] for stage in Stage if stage in fired]
    stages = _join(labels)

    if score <= 0:
        body = (
            "No common scam signals were found. "
            "This does not guarantee the message is safe."
        )
    elif score <= 3:
        body = (
            f"This message shows a weak sign of a scam: {stages}. "
            "Treat it with some care."
        )
    elif score <= 6:
        body = (
            f"This message shows signs often seen in scams: {stages}. "
            "Verify the sender through a channel you trust."
        )
    else:
        body = (
            f"This message shows several signs often seen in scams: {stages}. "
            "It is likely worth treating as a scam. "
            "Do not send money or share codes until you have verified it."
        )
    return f"{body} {DISCLAIMER}"
