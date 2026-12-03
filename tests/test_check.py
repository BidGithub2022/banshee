import pytest

from banshee.adapters.check import check_message, result_to_dict
from banshee.adapters.validate import InputError, normalize_phone


@pytest.mark.parametrize("raw,expected", [
    ("+1 202 555 0143", "+12025550143"),
    ("(202) 555-0143", "+12025550143"),
    ("202.555.0143", "+12025550143"),
    ("1-202-555-0143", "+12025550143"),
    ("+44 20 7946 0321", "+442079460321"),
])
def test_normalize_phone(raw, expected):
    assert normalize_phone(raw) == expected


@pytest.mark.parametrize("raw", [None, 12025550143, "call me", "555-0143", "+1234", "+" + "1" * 16, "1" * 40])
def test_normalize_phone_rejects(raw):
    with pytest.raises(InputError):
        normalize_phone(raw)


def test_known_sender_adds_reputation(demo_db):
    result = check_message("Grandma, it's me. Please call me back.", "(202) 555-0143")
    assert result.score == 4
    assert [s.rule_id for s in result.signals] == ["reputation.known_number"]


def test_unknown_or_blank_sender_adds_nothing(demo_db):
    assert check_message("hello there", "+1 202 555 0199").score == 0
    assert check_message("hello there", "   ").score == 0
    assert check_message("hello there", None).score == 0


def test_similar_message_without_sender(demo_db):
    text = "Hi mum, I lost my phone. This is my new number. Can you send me money for a new one today?"
    assert [s.rule_id for s in check_message(text).signals] == ["reputation.similar_message"]


def test_family_threat_from_reported_number_scores_ten(demo_db):
    text = "send 10000$ soon otherwise your family will be in danger"
    assert check_message(text, "+12025550143").score == 10


def test_works_without_database():
    assert check_message("Send a gift card", "+12025550143").score == 4  # text rule only


def test_invalid_sender_raises(demo_db):
    with pytest.raises(InputError):
        check_message("hello", "not a number")


def test_result_to_dict_shape(demo_db):
    body = result_to_dict(check_message("hello", "+12025550143"))
    assert set(body) == {"score", "signals", "reason"}
    assert body["signals"] == [{"stage": "reputation", "matched_text": "+12025550143", "weight": 4}]
