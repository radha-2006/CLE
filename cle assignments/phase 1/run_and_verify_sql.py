

import sqlite3
from pathlib import Path
import setup_sqlite_db

BASE_DIR = Path(__file__).resolve().parent
SQL_DIR = BASE_DIR / "sql"
OUT_DIR = BASE_DIR / "output"
DB_PATH = BASE_DIR / "lego_1975_2025.db"


def split_sql_statements(sql_text: str) -> list[tuple[str, str]]:
    """Split SQL text into (leading_comments, statement) pairs using sqlite3.complete_statement."""
    statements: list[tuple[str, str]] = []
    buffer_lines: list[str] = []
    comment_lines: list[str] = []

    for line in sql_text.splitlines():
        stripped = line.strip()
        if not buffer_lines and (not stripped or stripped.startswith("--")):
            if stripped.startswith("--"):
                comment_lines.append(stripped.lstrip("- ").strip())
            continue

        buffer_lines.append(line)
        candidate = "\n".join(buffer_lines)
        if sqlite3.complete_statement(candidate + "\n"):
            stmt = candidate.strip()
            if stmt:
                statements.append(("\n".join(comment_lines), stmt))
            buffer_lines = []
            comment_lines = []

    return statements


def format_markdown_table(headers: list[str], rows: list[tuple], max_rows: int = 40) -> str:
    if not rows:
        return "_0 rows returned._"
    display_rows = rows[:max_rows]
    lines = [
        "| " + " | ".join(str(h) for h in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in display_rows:
        cells = [str(c).replace("|", "\\|") if c is not None else "NULL" for c in row]
        lines.append("| " + " | ".join(cells) + " |")
    if len(rows) > max_rows:
        lines.append(f"\n_Showing {max_rows} of {len(rows)} rows._")
    return "\n".join(lines)


def extract_title(comment_block: str, fallback: str) -> str:
    lines = [
        ln for ln in comment_block.splitlines()
        if ln and not ln.startswith("====") and not ln.startswith("----")
    ]
    for ln in lines:
        if any(ln.startswith(prefix) for prefix in ("Q", "WF-", "Inspect", "Verification")):
            return ln
    return lines[-1] if lines else fallback


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    setup_sqlite_db.main()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    report_parts: list[str] = [
        "# Phase 1 — Executed SQL Verification & Analytics Report",
        "",
        "Database: `lego_1975_2025.db` (SQLite " + sqlite3.sqlite_version + ")",
        "",
    ]

    sql_files = [
        "01_ddl_and_data_modeling.sql",
        "02_core_topics_practice.sql",
        "03_window_functions_10_queries.sql",
        "04_mini_project_analytics_report.sql",
    ]

    total_queries = 0
    for fname in sql_files:
        path = SQL_DIR / fname
        sql_text = path.read_text(encoding="utf-8")
        stmts = split_sql_statements(sql_text)
        print(f"\n=== Running {fname} ({len(stmts)} statements) ===")
        report_parts.append(f"## Script: `{fname}`\n")

        for idx, (comments, stmt) in enumerate(stmts, start=1):
            cur = conn.execute(stmt)
            total_queries += 1
            if cur.description is not None:
                headers = [d[0] for d in cur.description]
                rows = cur.fetchall()
                title = extract_title(comments, f"Statement {idx}")
                print(f"  [OK] #{idx}: {title} -> {len(rows)} rows")
                report_parts.append(f"### {title}\n")
                report_parts.append(format_markdown_table(headers, rows) + "\n")
            else:
                print(f"  [OK] #{idx}: DDL/DML executed")

        conn.commit()

    conn.close()

    report_path = OUT_DIR / "report_results.md"
    report_path.write_text("\n".join(report_parts), encoding="utf-8")
    print(f"\nALL VERIFIED: {total_queries} statements executed cleanly. Report -> {report_path}")


if __name__ == "__main__":
    main()
