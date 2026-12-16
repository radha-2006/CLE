
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "lego_1975_2025.db"


def load_raw_tables(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS raw_lego_themes;
        DROP TABLE IF EXISTS raw_lego_sets;
        DROP TABLE IF EXISTS raw_lego_minifigures;

        CREATE TABLE raw_lego_themes (
            id            INTEGER PRIMARY KEY,
            theme_name    TEXT NOT NULL,
            parent_theme  TEXT NOT NULL,
            total_sets    INTEGER NOT NULL
        );

        CREATE TABLE raw_lego_sets (
            set_num           TEXT PRIMARY KEY,
            name              TEXT NOT NULL,
            year              INTEGER NOT NULL,
            theme_name        TEXT NOT NULL,
            parent_theme      TEXT NOT NULL,
            num_parts         INTEGER NOT NULL,
            num_minifigs      INTEGER NOT NULL,
            num_unique_colors INTEGER NOT NULL,
            has_minifigs      TEXT NOT NULL,
            img_url           TEXT NOT NULL
        );

        CREATE TABLE raw_lego_minifigures (
            fig_num             TEXT PRIMARY KEY,
            name                TEXT NOT NULL,
            num_parts           INTEGER NOT NULL,
            img_url             TEXT NOT NULL,
            total_sets_appeared INTEGER NOT NULL
        );
        """
    )

    with open(DATA_DIR / "lego_themes_1975_2025.csv", encoding="utf-8") as f:
        rows = [
            (int(r["id"]), r["theme_name"], r["parent_theme"], int(r["total_sets"]))
            for r in csv.DictReader(f)
        ]
        cur.executemany(
            "INSERT INTO raw_lego_themes (id, theme_name, parent_theme, total_sets) VALUES (?, ?, ?, ?)",
            rows,
        )

    with open(DATA_DIR / "lego_sets_1975_2025.csv", encoding="utf-8") as f:
        rows = [
            (
                r["set_num"],
                r["name"],
                int(r["year"]),
                r["theme_name"],
                r["parent_theme"],
                int(r["num_parts"]),
                int(r["num_minifigs"]),
                int(r["num_unique_colors"]),
                r["has_minifigs"],
                r["img_url"],
            )
            for r in csv.DictReader(f)
        ]
        cur.executemany(
            """
            INSERT INTO raw_lego_sets (
                set_num, name, year, theme_name, parent_theme,
                num_parts, num_minifigs, num_unique_colors, has_minifigs, img_url
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )

    with open(DATA_DIR / "lego_minifigures_1975_2025.csv", encoding="utf-8") as f:
        rows = [
            (
                r["fig_num"],
                r["name"],
                int(r["num_parts"]),
                r["img_url"],
                int(r["total_sets_appeared"]),
            )
            for r in csv.DictReader(f)
        ]
        cur.executemany(
            """
            INSERT INTO raw_lego_minifigures (
                fig_num, name, num_parts, img_url, total_sets_appeared
            ) VALUES (?, ?, ?, ?, ?)
            """,
            rows,
        )

    conn.commit()


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    load_raw_tables(conn)

    for table in ("raw_lego_themes", "raw_lego_sets", "raw_lego_minifigures"):
        cnt = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"Loaded {table}: {cnt} rows")

    conn.close()


if __name__ == "__main__":
    main()
