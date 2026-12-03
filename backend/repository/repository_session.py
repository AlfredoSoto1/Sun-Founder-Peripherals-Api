"""SQLite data access for the single active client session."""

import sqlite3

from backend.utils.api_database import Database


class SessionRepository:
    """Persist and acquire the application's single active session slot."""

    def __init__(self, database: Database) -> None:
        self._database = database
        self._initialize_schema()

    def _initialize_schema(self) -> None:
        """Create the one-row session table when the application starts."""
        create_session_table_query = """
            CREATE TABLE IF NOT EXISTS active_session (
                id INTEGER PRIMARY KEY,
                ip_address TEXT NOT NULL,
                acquired_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CHECK (id = 1)
            )
        """
        connection = self._database.get_connection()
        try:
            with connection:
                connection.execute(create_session_table_query)
        finally:
            connection.close()

    def drop(self, ip_address: str) -> bool:
        """Remove the active session only when it belongs to this IP."""
        drop_session_query = """
            DELETE FROM active_session
            WHERE id = 1
                AND ip_address = :ip_address
            RETURNING id
        """
        connection = self._database.get_connection()
        try:
            with connection:
                row = connection.execute(
                    drop_session_query,
                    {"ip_address": ip_address},
                ).fetchone()
                return row is not None
        finally:
            connection.close()

    def acquire(self, ip_address: str) -> bool:
        """Acquire the session for this IP if the slot is free or already owned."""
        acquire_session_query = """
            INSERT INTO active_session (id, ip_address)
            VALUES (1, :ip_address)
            ON CONFLICT (id) DO UPDATE
            SET ip_address = excluded.ip_address
            WHERE active_session.ip_address = excluded.ip_address
            RETURNING ip_address
        """
        connection = self._database.get_connection()
        try:
            with connection:
                row = connection.execute(
                    acquire_session_query,
                    {"ip_address": ip_address},
                ).fetchone()
                return row is not None
        finally:
            connection.close()
