#!/usr/bin/env python3
"""CLI activity logger — log what you're working on to a local SQLite database."""

import argparse
import os
import socket
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DB_DEFAULT = Path.home() / ".activity_log" / "activity_log.db"


def get_db_path(db_arg):
    if db_arg:
        return Path(db_arg)
    env = os.environ.get("ACTIVITY_LOG_DB")
    if env:
        return Path(env)
    return DB_DEFAULT


def init_db(db_path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT    NOT NULL,
            project   TEXT,
            task      TEXT    NOT NULL,
            machine   TEXT    NOT NULL
        )
    """)
    conn.commit()
    return conn


def log_entry(conn):
    print("\n--- Activity Log ---")
    project = input("Project (optional, press Enter to skip): ").strip() or None
    task = input("Task: ").strip()
    if not task:
        print("Task is required. Entry not saved.")
        return
    timestamp = datetime.now().isoformat(timespec="seconds")
    machine = socket.gethostname()
    conn.execute(
        "INSERT INTO activity_log (timestamp, project, task, machine) VALUES (?, ?, ?, ?)",
        (timestamp, project, task, machine),
    )
    conn.commit()
    print(f"Logged at {timestamp}")


def review_entries(conn, args):
    conditions = []
    params = []

    if args.today:
        today = datetime.now().date().isoformat()
        conditions.append("date(timestamp) = ?")
        params.append(today)
    elif args.days:
        cutoff = (datetime.now() - timedelta(days=args.days)).isoformat(timespec="seconds")
        conditions.append("timestamp >= ?")
        params.append(cutoff)

    if args.project:
        conditions.append("project LIKE ?")
        params.append(f"%{args.project}%")

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    limit = args.limit if args.limit else 20

    rows = conn.execute(
        f"SELECT timestamp, project, task, machine FROM activity_log {where} ORDER BY timestamp DESC LIMIT ?",
        params + [limit],
    ).fetchall()

    if not rows:
        print("No entries found.")
        return

    col_w = [19, 20, 45, 20]
    headers = ["Timestamp", "Project", "Task", "Machine"]
    print()
    print("  ".join(h.ljust(w) for h, w in zip(headers, col_w)))
    print("  ".join("-" * w for w in col_w))
    for ts, proj, task, machine in rows:
        proj = (proj or "")
        def trunc(s, w):
            return s if len(s) <= w else s[:w - 1] + "…"
        print("  ".join(trunc(v, w).ljust(w) for v, w in zip([ts, proj, task, machine], col_w)))
    print(f"\n{len(rows)} entr{'y' if len(rows) == 1 else 'ies'} shown.")


def main():
    parser = argparse.ArgumentParser(
        description="CLI activity logger",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python activity_log.py                    log what you're working on
  python activity_log.py review             show last 20 entries
  python activity_log.py review --today     show today's entries
  python activity_log.py review --days 7    show last 7 days
  python activity_log.py review --project "Alpha"
  python activity_log.py review --limit 50
""",
    )
    parser.add_argument("--db", metavar="PATH", help="path to SQLite database (overrides ACTIVITY_LOG_DB env var)")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("log", help="log what you're working on (default when no subcommand given)")

    rev = sub.add_parser("review", help="review logged entries")
    rev.add_argument("--today", action="store_true", help="show today's entries only")
    rev.add_argument("--days", type=int, metavar="N", help="show entries from the last N days")
    rev.add_argument("--project", metavar="NAME", help="filter by project name (partial match)")
    rev.add_argument("--limit", type=int, metavar="N", help="max entries to show (default 20)")

    args = parser.parse_args()

    db_path = get_db_path(args.db)
    conn = init_db(db_path)

    try:
        if args.command == "review":
            review_entries(conn, args)
        else:
            log_entry(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
