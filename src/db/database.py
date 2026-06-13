import sqlite3
import os
from contextlib import contextmanager
from pathlib import Path


class Database:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.environ.get("DATABASE_PATH", "biteplate.db")
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        schema_path = Path(__file__).parent / "schema.sql"
        with open(schema_path, "r") as f:
            schema = f.read()
        with self.get_connection() as conn:
            conn.executescript(schema)

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @contextmanager
    def transaction(self):
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        with self.transaction() as conn:
            return conn.execute(query, params)

    def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        with self.get_connection() as conn:
            row = conn.execute(query, params).fetchone()
            return dict(row) if row else None

    def fetch_all(self, query: str, params: tuple = ()) -> list[dict]:
        with self.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]


_db_instance: Database | None = None


def get_db() -> Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance


def init_db(db_path: str = None) -> Database:
    global _db_instance
    _db_instance = Database(db_path)
    return _db_instance
