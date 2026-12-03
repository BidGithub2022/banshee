"""Local reputation database (SQLite), opened read-only for lookups.

This stands in for a shared scam-report service. Only this module knows the
data lives in SQLite, so moving to a remote API later means replacing this
adapter while scoring, the CLI, the web UI and the MCP server stay the same.
"""
import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple, Union

DB_ENV_VAR = "BANSHEE_DB"
DEFAULT_DB_PATH = Path("data") / "reputation.db"


@dataclass(frozen=True)
class ReportedNumber:
    number: str
    label: str
    source: str
    reported_at: str


@dataclass(frozen=True)
class ReportedMessage:
    id: int
    text: str
    number: Optional[str]
    label: str
    source: str
    reported_at: str


def db_path_from_env() -> Path:
    """BANSHEE_DB if set, else data/reputation.db relative to the working directory."""
    return Path(os.environ.get(DB_ENV_VAR) or DEFAULT_DB_PATH)


class ReputationStore:
    """Read-only lookups. A missing database means no matches, not an error."""

    def __init__(self, path: Union[str, Path]):
        self.path = Path(path)

    @classmethod
    def from_env(cls) -> "ReputationStore":
        return cls(db_path_from_env())

    @property
    def available(self) -> bool:
        return self.path.is_file()

    def _connect(self) -> sqlite3.Connection:
        # mode=ro: lookups can never change the data.
        return sqlite3.connect(self.path.resolve().as_uri() + "?mode=ro", uri=True)

    def find_number(self, number: str) -> Optional[ReportedNumber]:
        """Exact match on a normalized number such as +12025550143."""
        if not self.available:
            return None
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT number, label, source, reported_at "
                "FROM reported_numbers WHERE number = ?",
                (number,),
            ).fetchone()
        return ReportedNumber(*row) if row else None

    def reported_messages(self) -> Tuple[ReportedMessage, ...]:
        """All reported messages, oldest id first."""
        if not self.available:
            return ()
        with closing(self._connect()) as conn:
            rows = conn.execute(
                "SELECT id, text, number, label, source, reported_at "
                "FROM reported_messages ORDER BY id"
            ).fetchall()
        return tuple(ReportedMessage(*row) for row in rows)
