import pandas as pd

def run_quality_checks(engine, table: str):
    results = {}
    # Missing values
    try:
        q = f"SELECT * FROM {table} WHERE 1=0"  # schema probe
        cols = pd.read_sql(q, engine).columns
        missing_parts = [f"{c} IS NULL OR {c} = ''" for c in cols if c]
        if missing_parts:
            sql = f"SELECT * FROM {table} WHERE " + " OR ".join(missing_parts[:5])
            results["Rows with missing values"] = pd.read_sql(sql, engine)
    except Exception:
        pass

    # Simple duplicate check on first column
    try:
        cols = pd.read_sql(f"SELECT * FROM {table} LIMIT 0", engine).columns
        if len(cols):
            col = cols[0]
            sql = f"SELECT {col}, COUNT(*) as cnt FROM {table} GROUP BY {col} HAVING COUNT(*) > 1"
            results[f"Possible duplicates on {col}"] = pd.read_sql(sql, engine)
    except Exception:
        pass

    return results
