from sqlalchemy import create_engine, text

from db_manager import DatabaseManager


def test_execute_change_runs_sqlalchemy2_statement(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE items (id INTEGER, name TEXT)"))
        conn.execute(text("INSERT INTO items VALUES (1, 'keep'), (2, 'drop')"))

    db = DatabaseManager()
    db.execute_change(engine, "DELETE FROM items WHERE id = 2")

    with engine.connect() as conn:
        rows = conn.execute(text("SELECT id, name FROM items ORDER BY id")).fetchall()
    assert rows == [(1, "keep")]


def test_raw_string_execute_is_rejected_by_sqlalchemy2():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE items (id INTEGER)"))
        try:
            conn.execute("DELETE FROM items")
            raised = False
        except Exception:
            raised = True
    assert raised
