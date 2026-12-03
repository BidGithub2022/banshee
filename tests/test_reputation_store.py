import json
import re
import sqlite3
from pathlib import Path

import pytest

from banshee.adapters.reputation_store import ReputationStore
from banshee.adapters.seed import SeedError, build_database, main as seed_main
DEMO_SEED = Path(__file__).resolve().parents[1] / "data" / "demo_seed.json"

# North American 555-0100..0199 and UK drama range 020 7946 0000..0999.
FICTIONAL = re.compile(r"\+1\d{3}55501\d{2}|\+442079460\d{3}")


def test_demo_seed_uses_only_fictional_numbers():
    seed = json.loads(DEMO_SEED.read_text())
    numbers = [e["number"] for e in seed["numbers"]]
    numbers += [e["number"] for e in seed["messages"] if e.get("number")]
    for raw in numbers:
        digits = "+" + re.sub(r"\D", "", raw)
        assert FICTIONAL.fullmatch(digits), raw


def test_find_number_hit_and_miss(demo_db):
    store = ReputationStore(demo_db)
    hit = store.find_number("+12025550143")
    assert hit.label == "Family emergency extortion" and hit.source == "demo"
    assert store.find_number("+12025550199") is None


def test_injection_style_input_is_just_a_miss(demo_db):
    assert ReputationStore(demo_db).find_number("' OR 1=1 --") is None


def test_reported_messages_in_id_order(demo_db):
    messages = ReputationStore(demo_db).reported_messages()
    assert len(messages) == 6
    assert [m.id for m in messages] == sorted(m.id for m in messages)
    assert messages[0].number == "+12025550143"


def test_missing_database_means_no_matches(tmp_path):
    store = ReputationStore(tmp_path / "nope.db")
    assert not store.available
    assert store.find_number("+12025550143") is None
    assert store.reported_messages() == ()


def test_lookups_are_read_only(demo_db):
    with pytest.raises(sqlite3.OperationalError):
        ReputationStore(demo_db)._connect().execute("DELETE FROM reported_numbers")


@pytest.mark.parametrize("seed", [
    [],
    {"numbers": "x"},
    {"numbers": ["x"]},
    {"numbers": [{"number": "abc", "label": "x", "reported_at": "2026-01-01"}]},
    {"numbers": [{"number": "+12025550143", "reported_at": "2026-01-01"}]},
    {"messages": [{"text": "", "label": "x", "reported_at": "2026-01-01"}]},
])
def test_bad_seed_rejected_and_nothing_written(seed, tmp_path):
    path = tmp_path / "r.db"
    with pytest.raises(SeedError):
        build_database(seed, path)
    assert not path.exists()


def test_rebuild_replaces_old_data(tmp_path):
    path = tmp_path / "r.db"
    entry = {"number": "+1 202 555 0101", "label": "x", "reported_at": "2026-01-01"}
    assert build_database({"numbers": [entry]}, path) == (1, 0)
    assert build_database({"numbers": []}, path) == (0, 0)
    assert ReputationStore(path).find_number("+12025550101") is None


def test_seed_cli(tmp_path, capsys):
    path = tmp_path / "r.db"
    assert seed_main(["--seed", str(DEMO_SEED), "--db", str(path)]) == 0
    assert "5 numbers and 6 messages" in capsys.readouterr().out
    assert seed_main(["--seed", str(tmp_path / "missing.json"), "--db", str(path)]) == 2
