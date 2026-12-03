from banshee.scoring import ScoreResult, score_message


def test_empty_message():
    result = score_message("")
    assert result == ScoreResult(0, (), result.reason)
    assert "No common scam signals" in result.reason


def test_one_stage_message():
    result = score_message("Please buy a gift card")
    assert result.score == 4
    assert [s.rule_id for s in result.signals] == ["payment.gift_card"]
    assert result.reason


def test_all_stages_message():
    result = score_message("IRS notice: pay immediately with bitcoin")
    assert result.score == 9
    assert {s.stage.value for s in result.signals} == {
        "impersonation", "urgency", "payment"
    }
