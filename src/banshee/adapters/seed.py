"""Build the local reputation database from a seed JSON file.

Usage, from the repository root:
    python -m banshee.adapters.seed
    python -m banshee.adapters.seed --seed data/demo_seed.json --db data/reputation.db

The database is rebuilt from scratch each time, then swapped into place, so a
failed build never leaves a half-written file behind.
"""
import argparse
import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from typing import List, Optional, Tuple

from banshee.adapters.reputation_store import db_path_from_env
from banshee.adapters.validate import InputError, normalize_phone, sanitize_message

DEFAULT_SEED_PATH = Path("data") / "demo_seed.json"

SCHEMA = """
CREATE TABLE reported_numbers (
    number      TEXT PRIMARY KEY,
    label       TEXT NOT NULL,
    source      TEXT NOT NULL,
    reported_at TEXT NOT NULL
);
CREATE TABLE reported_messages (
    id          INTEGER PRIMARY KEY,
    text        TEXT NOT NULL,
    number      TEXT,
    label       TEXT NOT NULL,
    source      TEXT NOT NULL,
    reported_at TEXT NOT NULL
);
"""


class SeedError(ValueError):
    """The seed file is malformed."""


def _entries(seed: dict, key: str) -> List[dict]:
    entries = seed.get(key, [])
    if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
        raise SeedError(f"'{key}' must be a list of objects.")
    return entries


def _required_text(entry: dict, key: str, where: str) -> str:
    value = entry.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SeedError(f"{where}: '{key}' must be non-empty text.")
    return value.strip()


def build_database(seed: dict, db_path: Path) -> Tuple[int, int]:
    """Validate the seed, write a fresh database, return (numbers, messages)."""
    if not isinstance(seed, dict):
        raise SeedError("Seed file must contain a JSON object.")
    source = seed.get("source", "seed")
    if not isinstance(source, str):
        raise SeedError("'source' must be text.")

    numbers: List[tuple] = []
    for i, entry in enumerate(_entries(seed, "numbers")):
        where = f"numbers[{i}]"
        try:
            number = normalize_phone(_required_text(entry, "number", where))
        except InputError as error:
            raise SeedError(f"{where}: {error}") from None
        numbers.append(
            (number, _required_text(entry, "label", where), source,
             _required_text(entry, "reported_at", where))
        )

    messages: List[tuple] = []
    for i, entry in enumerate(_entries(seed, "messages")):
        where = f"messages[{i}]"
        try:
            text = sanitize_message(_required_text(entry, "text", where))
            number = entry.get("number")
            number = normalize_phone(number) if number else None
        except InputError as error:
            raise SeedError(f"{where}: {error}") from None
        messages.append(
            (text, number, _required_text(entry, "label", where), source,
             _required_text(entry, "reported_at", where))
        )

    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = db_path.with_name(db_path.name + ".tmp")
    if tmp_path.exists():
        tmp_path.unlink()
    with closing(sqlite3.connect(tmp_path)) as conn:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT INTO reported_numbers (number, label, source, reported_at) "
            "VALUES (?, ?, ?, ?)",
            numbers,
        )
        conn.executemany(
            "INSERT INTO reported_messages (text, number, label, source, reported_at) "
            "VALUES (?, ?, ?, ?, ?)",
            messages,
        )
        conn.commit()
    os.replace(tmp_path, db_path)
    return len(numbers), len(messages)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="banshee-seed", description="Build the local reputation database."
    )
    parser.add_argument("--seed", type=Path, default=DEFAULT_SEED_PATH)
    parser.add_argument("--db", type=Path, default=None, help="Default: $BANSHEE_DB or data/reputation.db")
    args = parser.parse_args(argv)
    db_path = args.db or db_path_from_env()
    try:
        seed = json.loads(args.seed.read_text(encoding="utf-8"))
        counts = build_database(seed, db_path)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(f"Wrote {counts[0]} numbers and {counts[1]} messages to {db_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
