"""Provide SQLite connections for backend repositories."""

import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "database" / "sessions.sqlite3"


class Database:
    """Create SQLite connections to the project database."""

    def __init__(self, database_path: Path = DEFAULT_DATABASE_PATH) -> None:
        self._database_path = database_path

    def get_connection(self) -> sqlite3.Connection:
        """Return a configured connection, creating the database folder as needed."""
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self._database_path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection
