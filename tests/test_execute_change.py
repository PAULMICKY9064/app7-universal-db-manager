from sqlalchemy import create_engine, text

from db_manager import DatabaseManager


def test_execute_change_runs_raw_sql_on_sqlalchemy_2(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    manager = DatabaseManager()
    db_path = tmp_path / "target.db"
    engine = create_engine(f"sqlite:///{db_path}")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE items (id INTEGER, note TEXT)"))
        conn.execute(text("INSERT INTO items VALUES (1, 'old')"))

    manager.execute_change(engine, "UPDATE items SET note='new:value' WHERE id=1")

    with engine.connect() as conn:
        note = conn.execute(text("SELECT note FROM items WHERE id=1")).scalar_one()
    assert note == "new:value"
