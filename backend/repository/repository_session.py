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

    def has_active_session(self) -> bool:
        """Return whether the singleton session slot currently has an owner."""
        find_active_session_query = """
            SELECT 1
            FROM active_session
            WHERE id = 1
        """
        connection = self._database.get_connection()
        try:
            row = connection.execute(find_active_session_query).fetchone()
            return row is not None
        finally:
            connection.close()

    def is_owned_by(self, ip_address: str) -> bool:
        """Return whether the active session belongs to the given IP."""
        find_session_owner_query = """
            SELECT 1
            FROM active_session
            WHERE id = 1
                AND ip_address = :ip_address
        """
        connection = self._database.get_connection()
        try:
            row = connection.execute(
                find_session_owner_query,
                {"ip_address": ip_address},
            ).fetchone()
            return row is not None
        finally:
            connection.close()

    def acquire(self, ip_address: str) -> bool:
        """Acquire the session only if the singleton slot is empty."""
        acquire_session_query = """
            INSERT INTO active_session (id, ip_address)
            SELECT 1, :ip_address
            WHERE NOT EXISTS (
                SELECT 1
                FROM active_session
                WHERE id = 1
            )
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
