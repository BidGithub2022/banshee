import pytest

from banshee.scoring.detect import detect, normalize
from banshee.scoring.models import Stage

EXAMPLES = [
    ("impersonation.bank", "Message from your bank."),
    ("impersonation.government", "This is the IRS calling."),
    ("impersonation.tech_support", "Microsoft Support has found a virus."),
    ("urgency.deadline", "Reply within 24 hours."),
    ("urgency.threat", "Your account will be suspended."),
    ("urgency.threat_to_person", "Your family will be in danger."),
    ("urgency.threat_to_person", "We will kidnap your son."),
    ("payment.money_demand", "wire 10000$ today"),
    ("payment.money_demand", "Send $10,000 now"),
    ("payment.gift_card", "Buy a gift card and send the code."),
    ("payment.crypto", "Send Bitcoin to this address."),
    ("payment.wire", "Make a wire transfer today."),
]


@pytest.mark.parametrize("rule_id,text", EXAMPLES)
def test_each_rule_fires(rule_id, text):
    assert rule_id in {s.rule_id for s in detect(text)}


def test_empty_and_whitespace_only():
    assert detect("") == ()
    assert detect("   \n\t ") == ()


def test_mixed_case():
    assert {s.rule_id for s in detect("GIFT CARD")} == {"payment.gift_card"}


def test_unicode_lookalikes_are_normalized():
    # Fullwidth letters fold to ASCII under NFKC.
    assert "payment.crypto" in {s.rule_id for s in detect("ＢＩＴＣＯＩＮ")}


def test_whitespace_runs_collapse():
    assert "payment.wire" in {s.rule_id for s in detect("wire \n  transfer")}


def test_rule_fires_at_most_once():
    signals = detect("gift card gift card gift cards")
    assert [s.rule_id for s in signals] == ["payment.gift_card"]


def test_word_boundaries():
    assert detect("Chirstmas shirs") == ()  # no bare "irs" match


def test_signals_sorted_by_stage_then_id():
    text = "Send bitcoin or a gift card immediately, says the IRS"
    ids = [s.rule_id for s in detect(text)]
    assert ids == [
        "impersonation.government",
        "urgency.deadline",
        "payment.crypto",
        "payment.gift_card",
    ]


def test_stages_reported():
    stages = {s.stage for s in detect("IRS: pay by gift card immediately")}
    assert stages == set(Stage) - {Stage.REPUTATION}


def test_matched_text_recorded():
    (signal,) = detect("Please buy a gift card")
    assert signal.matched_text == "gift card"


def test_normalize():
    assert normalize("  Hello \n WORLD ") == "hello world"
