import sqlite3
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import os

LOCAL_DB = "app7_local.db"

class DatabaseManager:
    def __init__(self):
        self._init_local()

    def _init_local(self):
        conn = sqlite3.connect(LOCAL_DB)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS connections (
                name TEXT PRIMARY KEY,
                db_type TEXT,
                host TEXT,
                port INTEGER,
                database TEXT,
                user TEXT,
                password TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                profile TEXT,
                action TEXT,
                details TEXT
            )
        """)
        conn.commit()
        conn.close()

    def save_connection(self, name, db_type, host, port, database, user, password):
        conn = sqlite3.connect(LOCAL_DB)
        conn.execute(
            "INSERT OR REPLACE INTO connections VALUES (?,?,?,?,?,?,?)",
            (name, db_type, host, port, database, user, password)
        )
        conn.commit()
        conn.close()

    def list_connections(self):
        conn = sqlite3.connect(LOCAL_DB)
        rows = conn.execute("SELECT name FROM connections").fetchall()
        conn.close()
        return [r[0] for r in rows]

    def get_engine(self, name):
        conn = sqlite3.connect(LOCAL_DB)
        row = conn.execute("SELECT * FROM connections WHERE name=?", (name,)).fetchone()
        conn.close()
        if not row:
            return None
        _, db_type, host, port, database, user, password = row
        password = quote_plus(password or "")
        if db_type == "postgresql":
            url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{database}"
        else:
            url = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
        return create_engine(url)

    def execute_change(self, engine, sql):
        """Run a confirmed change statement.

        SQLAlchemy 2 rejects raw SQL strings in Connection.execute().
        exec_driver_sql sends the statement to the driver unchanged, so
        user SQL that contains colons is not treated as bind parameters.
        """
        with engine.begin() as conn:
            conn.exec_driver_sql(sql)

    def log_action(self, profile, action, details):
        conn = sqlite3.connect(LOCAL_DB)
        conn.execute(
            "INSERT INTO audit_log (profile, action, details) VALUES (?,?,?)",
            (profile, action, details)
        )
        conn.commit()
        conn.close()

    def get_audit_log(self):
        conn = sqlite3.connect(LOCAL_DB)
        df = __import__("pandas").read_sql("SELECT * FROM audit_log ORDER BY id DESC LIMIT 100", conn)
        conn.close()
        return df
