"""Rule table. Rules are plain data: add or tune rules here, not in logic.

Patterns run against normalized text (NFKC, casefolded, whitespace collapsed),
so they are written in lowercase. Patterns must not express negation, so that
appending text to a message can only add matches.
"""
import re
from dataclasses import dataclass
from typing import Pattern, Tuple

from banshee.scoring.models import Stage


@dataclass(frozen=True)
class Rule:
    stage: Stage
    rule_id: str
    pattern: Pattern[str]
    weight: int


def _rule(stage: Stage, rule_id: str, pattern: str, weight: int) -> Rule:
    return Rule(stage, rule_id, re.compile(pattern), weight)


RULES: Tuple[Rule, ...] = (
    _rule(
        Stage.IMPERSONATION,
        "impersonation.bank",
        r"\byour bank\b|\bsecurity team\b|\bfraud (?:department|team)\b",
        2,
    ),
    _rule(
        Stage.IMPERSONATION,
        "impersonation.government",
        r"\birs\b|\binternal revenue\b|\bpolice\b|\bsocial security\b|\bcustoms\b",
        3,
    ),
    _rule(
        Stage.IMPERSONATION,
        "impersonation.tech_support",
        r"\b(?:microsoft|apple|amazon|google) (?:technical |tech )?support\b"
        r"|\btech support\b",
        3,
    ),
    _rule(
        Stage.URGENCY,
        "urgency.deadline",
        r"\bwithin \d+ (?:hours?|minutes?)\b|\bimmediately\b|\bfinal notice\b"
        r"|\burgent(?:ly)?\b|\bact now\b",
        2,
    ),
    _rule(
        Stage.URGENCY,
        "urgency.threat",
        r"\baccount (?:will be|has been|is) (?:closed|suspended|locked)\b"
        r"|\barrest(?:ed)?\b|\bsuspended\b|\blegal action\b",
        3,
    ),
    _rule(
        Stage.URGENCY,
        "urgency.threat_to_person",
        r"\bin danger\b|\bwill be (?:hurt|harmed|killed)\b"
        r"|\bkidnap(?:ped|ping)?\b|\b(?:hurt|harm|kill) you\b",
        3,
    ),
    _rule(
        Stage.PAYMENT,
        "payment.gift_card",
        r"\bgift ?cards?\b|\bitunes cards?\b",
        4,
    ),
    _rule(
        Stage.PAYMENT,
        "payment.crypto",
        r"\bbitcoin\b|\bbtc\b|\bcrypto(?:currency)?\b|\busdt\b",
        4,
    ),
    _rule(
        Stage.PAYMENT,
        "payment.wire",
        r"\bwire transfer\b|\bwestern union\b|\bmoneygram\b",
        3,
    ),
    _rule(
        Stage.PAYMENT,
        "payment.money_demand",
        # A pay/send/wire verb close to an amount of 3+ digits, e.g. "wire 10000$".
        r"\b(?:wire|send|pay|transfer|deposit)\b[^.!?\n]{0,15}"
        r"(?:\$ ?\d[\d,]{2,}|\d[\d,]{2,}(?:\.\d+)? ?(?:\$|(?:dollars|usd)\b))",
        3,
    ),
)
