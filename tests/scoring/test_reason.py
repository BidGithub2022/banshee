import pytest

from banshee.scoring import score_message
from banshee.scoring.reason import DISCLAIMER, build_reason

HALLOWEEN = ["ghost", "spook", "haunt", "banshee", "wail", "scream", "boo", "witch", "🎃", "👻"]

MESSAGES = {
    "Hello, lunch tomorrow?": 0,
    "Reply within 24 hours.": 2,
    "Send a gift card.": 4,
    "The IRS wants you to send a gift card.": 7,
    "IRS: your account will be suspended, pay by bitcoin.": 10,
}


@pytest.mark.parametrize("text,expected", MESSAGES.items())
def test_every_band_has_disclaimer_and_no_halloween_terms(text, expected):
    result = score_message(text)
    assert result.score == expected
    assert result.reason.endswith(DISCLAIMER)
    lowered = result.reason.lower()
    assert not any(term in lowered for term in HALLOWEEN)


def test_zero_band():
    reason = score_message("Hello, lunch tomorrow?").reason
    assert "No common scam signals" in reason
    assert "does not guarantee" in reason


def test_weak_band():
    result = score_message("Reply immediately")
    assert result.score == 2
    assert "weak sign" in result.reason


def test_medium_band():
    result = score_message("Send a gift card")
    assert result.score == 4
    assert "signs often seen in scams" in result.reason
    assert "several" not in result.reason


def test_high_band_says_likely_not_certain():
    result = score_message("IRS: your account will be suspended, pay by bitcoin.")
    assert "several signs" in result.reason
    assert "likely" in result.reason


def test_stage_labels_in_stage_order():
    reason = score_message("pay by bitcoin immediately, says the IRS").reason
    positions = [
        reason.index("pretending to be a trusted organization"),
        reason.index("pressure to act quickly"),
        reason.index("a request for money or payment"),
    ]
    assert positions == sorted(positions)


def test_build_reason_without_signals_does_not_crash():
    assert build_reason(5, []).endswith(DISCLAIMER)
