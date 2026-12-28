from sqlalchemy import create_engine, text
from sqlalchemy.exc import ObjectNotExecutableError

from db_manager import DatabaseManager


def _engine_with_items():
    engine = create_engine("sqlite:///:memory:")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE items (id INTEGER, name TEXT)"))
        conn.execute(text("INSERT INTO items VALUES (1, 'keep'), (2, 'drop')"))
    return engine


def test_execute_change_applies_confirmed_sql(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    engine = _engine_with_items()
    db = DatabaseManager()
    db.execute_change(engine, "DELETE FROM items WHERE id = 2")

    with engine.connect() as conn:
        rows = conn.exec_driver_sql("SELECT id, name FROM items ORDER BY id").fetchall()
    assert rows == [(1, "keep")]


def test_execute_change_allows_colons_in_sql_literals(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    engine = _engine_with_items()
    db = DatabaseManager()
    db.execute_change(engine, "UPDATE items SET name = 'see :details' WHERE id = 1")

    with engine.connect() as conn:
        rows = conn.exec_driver_sql("SELECT name FROM items WHERE id = 1").fetchall()
    assert rows == [("see :details",)]


def test_raw_string_execute_is_rejected_by_sqlalchemy2():
    engine = _engine_with_items()
    try:
        with engine.begin() as conn:
            conn.execute("DELETE FROM items")
        raised = False
    except ObjectNotExecutableError:
        raised = True
    assert raised
