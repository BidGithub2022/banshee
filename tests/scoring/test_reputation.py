from hypothesis import given, strategies as st

from banshee.scoring import score_message
from banshee.scoring.models import Stage
from banshee.scoring.reputation import (
    KNOWN_NUMBER_WEIGHT,
    containment,
    reputation_signals,
    shingles,
    similar_messages,
)

REPORTED = [
    "Hi mum, I lost my phone, this is my new number. Can you send me money for a new one today? I will pay you back.",
    "Your parcel is held at customs. Pay the release fee of $45 within 24 hours at the link below or it will be returned.",
]


def score_with_reputation(text, sender=None):
    return score_message(text, reputation_signals(text, sender, REPORTED))


def test_shingles_are_word_triples_of_normalized_text():
    assert shingles("Send   MONEY now!") == {("send", "money", "now")}
    assert shingles("too short") == frozenset()


def test_containment_bounds():
    s = shingles(REPORTED[0])
    assert containment(s, s) == 1.0
    assert containment(s, shingles("nothing alike here at all")) == 0.0
    assert containment(frozenset(), s) == 0.0


def test_reworded_variant_matches():
    variant = "Hi mum, I lost my phone. This is my new number. Can you send me money for a new one today?"
    assert [index for index, _ in similar_messages(variant, REPORTED)] == [0]


def test_unrelated_and_short_overlaps_do_not_match():
    assert similar_messages("Hi, this is my new number, save it!", REPORTED) == ()
    assert similar_messages("Lunch at noon tomorrow?", REPORTED) == ()


def test_known_number_signal():
    (signal,) = reputation_signals("hello", "+12025550143", [])
    assert signal.stage is Stage.REPUTATION
    assert signal.rule_id == "reputation.known_number"
    assert signal.matched_text == "+12025550143"
    assert signal.weight == KNOWN_NUMBER_WEIGHT


def test_similar_message_signal_has_excerpt():
    (signal,) = reputation_signals(REPORTED[0], None, REPORTED)
    assert signal.rule_id == "reputation.similar_message"
    assert signal.matched_text.startswith("Hi mum, I lost my phone")
    assert len(signal.matched_text) <= 60


def test_reputation_stage_capped_at_four():
    result = score_with_reputation(REPORTED[0], "+12025550143")
    reputation = [s for s in result.signals if s.stage is Stage.REPUTATION]
    assert len(reputation) == 2
    assert result.score == 4  # 4 + 3 capped to 4; the text itself has no rule hits


def test_reason_mentions_reported_scams():
    assert "reported in the local database" in score_with_reputation("hi", "+12025550143").reason


def test_no_reputation_signals_without_data():
    assert reputation_signals(REPORTED[0], None, []) == ()


@given(st.text(), st.text())
def test_appending_text_never_lowers_score_with_reputation(text, extra):
    assert score_with_reputation(text + " " + extra).score >= score_with_reputation(text).score


@given(st.sampled_from(REPORTED), st.text())
def test_reported_message_stays_matched_when_text_is_added(reported, extra):
    assert similar_messages(reported + " " + extra, REPORTED)


@given(st.text(), st.one_of(st.none(), st.just("+12025550143")))
def test_reputation_is_deterministic(text, sender):
    assert score_with_reputation(text, sender) == score_with_reputation(text, sender)
