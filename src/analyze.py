import sqlite3
import pandas as pd
from .config import DB, OUT, ROOT


def queries():
    blocks = (ROOT / "sql" / "analysis.sql").read_text().split("-- name:")[1:]
    return {b.split("\n", 1)[0].strip(): b.split("\n", 1)[1] for b in blocks}


def main():
    OUT.mkdir(exist_ok=True)
    with sqlite3.connect(DB) as con:
        for name, sql in queries().items():
            df = pd.read_sql(sql, con)
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"\n== {name}\n{df.to_string(index=False)}")


if __name__ == "__main__":
    main()
