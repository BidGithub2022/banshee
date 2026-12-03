"""Real messages the rules once missed. Keep these passing."""
import pytest

from banshee.scoring import score_message

# (message, minimum expected score)
SCAMS = [
    ("wire 10000$ immediately otherwise your family will be in danger", 7),
    ("Send $10,000 now or your family will be hurt", 6),
    ("Wire transfer $10000 immediately or your family will be in danger", 8),
]

# Ordinary messages that must stay at zero.
HONEST = [
    "Hi, are we still on for lunch tomorrow?",
    "Can you pay $20 for lunch?",
    "I will send 500 words by tomorrow.",
    "Please send the report to my email.",
]


@pytest.mark.parametrize("text,minimum", SCAMS)
def test_known_misses_now_score_high(text, minimum):
    assert score_message(text).score >= minimum


@pytest.mark.parametrize("text", HONEST)
def test_honest_messages_stay_zero(text):
    assert score_message(text).score == 0
