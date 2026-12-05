"""Read-only cycle-count reconciliation for ChangeGuard MFG."""
import csv
import io
import re
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent
KEYS = ("part_number", "revision", "location")
ERP_FIELDS = (*KEYS, "qty_on_hand", "min_qty")
COUNT_FIELDS = (*KEYS, "counted_qty")
MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 20_000
ACTIONS = {
    "Unlisted stock": "Verify the part, revision, and bin; check transfers and receipts.",
    "Count missing": "Recount the listed bin before classifying any variance.",
    "Shortage": "Recount; check issues, transfers, and receipts before adjusting.",
    "Overage": "Recount; check unapplied receipts and the recorded bin.",
    "Low stock": "Check demand and open orders before replenishing.",
    "Matched": "No count action needed.",
}


class InputError(ValueError):
    """A malformed or ambiguous reconciliation input."""


def parse_csv(data: bytes, fields: tuple, label: str) -> list[tuple]:
    if not data or len(data) > MAX_BYTES:
        raise InputError(f"{label}: expected a nonempty CSV of at most 2 MB.")
    try:
        stream = io.StringIO(data.decode("utf-8-sig"), newline="")
        reader = csv.DictReader(stream, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(fields) or set(headers) != set(fields):
            raise InputError(f"{label}: expected columns {', '.join(fields)}.")
        rows, seen = [], set()
        for row in reader:
            line = reader.line_num
            if len(rows) >= MAX_ROWS:
                raise InputError(f"{label}: at most {MAX_ROWS:,} data rows.")
            if None in row or any(v is None for v in row.values()):
                raise InputError(f"{label}, line {line}: wrong number of fields.")
            key = tuple(row[k].strip().upper() for k in KEYS)
            if any(not re.fullmatch(r"[A-Z0-9][A-Z0-9 _./-]{0,63}", s) for s in key):
                raise InputError(f"{label}, line {line}: invalid part, revision, or location.")
            if key in seen:
                raise InputError(f"{label}, line {line}: duplicate part/revision/location ({' / '.join(key)}).")
            seen.add(key)
            quantities = []
            for name in fields[len(KEYS):]:
                value = row[name].strip()
                if not re.fullmatch(r"[0-9]{1,9}", value):
                    raise InputError(f"{label}, line {line}: {name} must be a nonnegative whole number (up to 9 digits).")
                quantities.append(int(value))
            rows.append((*key, *quantities))
        return rows
    except (UnicodeError, csv.Error) as exc:
        raise InputError(f"{label}: use a valid UTF-8 CSV.") from exc


def reconcile(erp_csv: bytes, count_csv: bytes) -> list[dict]:
    erp = parse_csv(erp_csv, ERP_FIELDS, "ERP export")
    counts = parse_csv(count_csv, COUNT_FIELDS, "Physical counts")
    if not (erp or counts):
        raise InputError("Both files are header-only. Provide at least one stock row.")
    with duckdb.connect(":memory:") as conn:
        conn.execute("CREATE TABLE erp(part_number VARCHAR, revision VARCHAR, location VARCHAR, qty_on_hand BIGINT, min_qty BIGINT)")
        conn.execute("CREATE TABLE counts(part_number VARCHAR, revision VARCHAR, location VARCHAR, counted_qty BIGINT)")
        if erp:
            conn.executemany("INSERT INTO erp VALUES (?, ?, ?, ?, ?)", erp)
        if counts:
            conn.executemany("INSERT INTO counts VALUES (?, ?, ?, ?)", counts)
        result = conn.execute((ROOT / "reconcile.sql").read_text(encoding="utf-8"))
        columns = [field[0] for field in result.description]
        rows = [dict(zip(columns, row)) for row in result.fetchall()]
    for row in rows:
        row["next_step"] = ACTIONS[row["status"]]
    return rows


def metrics(rows: list[dict]) -> dict:
    paired = [r for r in rows if r["variance"] is not None]
    return {
        "locations": len(rows),
        "exact_matches": sum(r["variance"] == 0 for r in paired),
        "compared": len(paired),
        "units_short": sum(-min(r["variance"], 0) for r in paired),
        "review_rows": sum(r["status"] != "Matched" for r in rows),
    }


def to_csv(rows: list[dict]) -> str:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=[
        *KEYS, "erp_qty", "counted_qty", "min_qty", "variance",
        "below_minimum", "status", "next_step",
    ])
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()
