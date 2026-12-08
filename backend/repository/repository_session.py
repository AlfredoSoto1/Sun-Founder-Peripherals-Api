"""SQLite data access for the single active client session."""

from backend.utils.api_database import Database


SESSION_IDLE_SECONDS = 120


class SessionRepository:
    """Persist and acquire the application's single active session slot."""

    def __init__(self, database: Database) -> None:
        self._database = database
        self._create_schema()
        if not self._has_activity_column():
            self._add_activity_column()

    def _create_schema(self) -> None:
        """Create the one-row session table when the application starts."""
        create_session_table_query = """
            CREATE TABLE IF NOT EXISTS active_session (
                id INTEGER PRIMARY KEY,
                ip_address TEXT NOT NULL,
                acquired_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                last_activity_at INTEGER NOT NULL DEFAULT 0,
                CHECK (id = 1)
            )
        """
        connection = self._database.get_connection()
        try:
            with connection:
                connection.execute(create_session_table_query)
        finally:
            connection.close()

    def _has_activity_column(self) -> bool:
        """Check whether an existing database already has the activity column."""
        find_column_query = """
            SELECT 1
            FROM pragma_table_info('active_session')
            WHERE name = :column_name
        """
        connection = self._database.get_connection()
        try:
            row = connection.execute(
                find_column_query,
                {"column_name": "last_activity_at"},
            ).fetchone()
            return row is not None
        finally:
            connection.close()

    def _add_activity_column(self) -> None:
        """Upgrade databases created before idle expiration was available."""
        add_column_query = """
            ALTER TABLE active_session
            ADD COLUMN last_activity_at INTEGER NOT NULL DEFAULT 0
        """
        connection = self._database.get_connection()
        try:
            with connection:
                connection.execute(add_column_query)
        finally:
            connection.close()

    def expire_idle(self) -> None:
        """Release the slot after two minutes without an authorized call."""
        expire_session_query = """
            DELETE FROM active_session
            WHERE id = 1
                AND last_activity_at <= CAST(strftime('%s', 'now') AS INTEGER)
                    - :idle_seconds
        """
        connection = self._database.get_connection()
        try:
            with connection:
                connection.execute(
                    expire_session_query,
                    {"idle_seconds": SESSION_IDLE_SECONDS},
                )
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

    def refresh_if_active(self, ip_address: str) -> bool:
        """Atomically authorize and refresh a session that has not expired."""
        refresh_session_query = """
            UPDATE active_session
            SET last_activity_at = CAST(strftime('%s', 'now') AS INTEGER)
            WHERE id = 1
                AND ip_address = :ip_address
                AND last_activity_at > CAST(strftime('%s', 'now') AS INTEGER)
                    - :idle_seconds
            RETURNING id
        """
        connection = self._database.get_connection()
        try:
            with connection:
                row = connection.execute(
                    refresh_session_query,
                    {"ip_address": ip_address, "idle_seconds": SESSION_IDLE_SECONDS},
                ).fetchone()
                return row is not None
        finally:
            connection.close()

    def acquire(self, ip_address: str) -> bool:
        """Acquire the session only if the singleton slot is empty."""
        acquire_session_query = """
            INSERT INTO active_session (id, ip_address, last_activity_at)
            SELECT 1, :ip_address, CAST(strftime('%s', 'now') AS INTEGER)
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
