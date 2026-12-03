import json
from pathlib import Path

import pytest

from banshee.adapters.seed import build_database

DEMO_SEED = Path(__file__).resolve().parents[1] / "data" / "demo_seed.json"


@pytest.fixture(autouse=True)
def no_database_by_default(tmp_path, monkeypatch):
    """Point BANSHEE_DB at a missing file so the real demo DB never affects tests."""
    monkeypatch.setenv("BANSHEE_DB", str(tmp_path / "missing.db"))


@pytest.fixture
def demo_db(tmp_path, monkeypatch):
    """Build the demo database in a temp dir and point BANSHEE_DB at it."""
    path = tmp_path / "reputation.db"
    build_database(json.loads(DEMO_SEED.read_text()), path)
    monkeypatch.setenv("BANSHEE_DB", str(path))
    return path
