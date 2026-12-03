from hypothesis import given, strategies as st

from banshee.scoring import score_message
from banshee.scoring.models import Signal, Stage
from banshee.scoring.score import compute_score

TRIGGERS = [
    "your bank", "the irs", "microsoft support",
    "within 24 hours", "your account will be suspended",
    "gift card", "bitcoin", "wire transfer",
]


@given(st.text())
def test_score_is_int_in_range(text):
    score = score_message(text).score
    assert isinstance(score, int)
    assert 0 <= score <= 10


@given(st.text(), st.sampled_from(TRIGGERS))
def test_adding_a_signal_never_lowers_score(text, phrase):
    assert score_message(text + " " + phrase).score >= score_message(text).score


@given(st.text(), st.lists(st.sampled_from(TRIGGERS)))
def test_appending_many_signals_is_monotone(text, phrases):
    current = score_message(text).score
    for phrase in phrases:
        text = text + " " + phrase
        new = score_message(text).score
        assert new >= current
        current = new


@given(st.text())
def test_deterministic(text):
    assert score_message(text) == score_message(text)


def test_empty_scores_zero():
    assert score_message("").score == 0


def test_single_stage_capped_at_four():
    text = "gift card, bitcoin and a wire transfer"
    assert score_message(text).score == 4


def test_all_stages_clamped_to_ten():
    text = "IRS says your account will be suspended, pay by bitcoin now"
    assert score_message(text).score == 10


def test_compute_score_empty_and_cap():
    assert compute_score([]) == 0
    big = [Signal(s, f"{s.value}.x", "x", 100) for s in Stage]
    assert compute_score(big) == 10
