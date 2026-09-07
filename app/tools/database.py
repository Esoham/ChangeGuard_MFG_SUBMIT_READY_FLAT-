from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

DEFAULT_DB = Path(__file__).resolve().parents[2] / "demo_data" / "changeguard.db"


def connect(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def rows(conn: sqlite3.Connection, sql: str, params: Iterable[object] = ()) -> list[dict]:
    cur = conn.execute(sql, tuple(params))
    return [dict(r) for r in cur.fetchall()]


def row(conn: sqlite3.Connection, sql: str, params: Iterable[object] = ()) -> dict | None:
    cur = conn.execute(sql, tuple(params))
    r = cur.fetchone()
    return dict(r) if r else None
