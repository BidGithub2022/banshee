from banshee.scoring.models import Stage
from banshee.scoring.rules import RULES


def test_rule_ids_are_unique():
    ids = [r.rule_id for r in RULES]
    assert len(ids) == len(set(ids))


def test_rule_id_prefix_matches_stage():
    for r in RULES:
        assert r.rule_id.startswith(r.stage.value + ".")


def test_weights_are_non_negative_ints():
    for r in RULES:
        assert isinstance(r.weight, int) and r.weight >= 0


def test_every_text_stage_has_a_rule():
    # Reputation signals come from database lookups, not text rules.
    assert {r.stage for r in RULES} == set(Stage) - {Stage.REPUTATION}


def test_patterns_have_no_lookaround_negation():
    for r in RULES:
        assert "(?!" not in r.pattern.pattern
        assert "(?<!" not in r.pattern.pattern
