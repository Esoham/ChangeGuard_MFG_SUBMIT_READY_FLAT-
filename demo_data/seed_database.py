from __future__ import annotations

import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "demo_data" / "changeguard.db"
GT = ROOT / "evals" / "cases" / "ground_truth.json"
TENANT = "NORTHSTAR-MFG"

SCHEMA = """
DROP TABLE IF EXISTS engineering_changes;
DROP TABLE IF EXISTS bom_items;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS purchase_orders;
DROP TABLE IF EXISTS work_orders;
DROP TABLE IF EXISTS quality_docs;
DROP TABLE IF EXISTS substitution_rules;

CREATE TABLE engineering_changes (
  change_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, part_number TEXT NOT NULL,
  old_revision TEXT NOT NULL, new_revision TEXT NOT NULL, effective_date TEXT NOT NULL,
  reason TEXT NOT NULL, severity TEXT NOT NULL, use_up_allowed INTEGER NOT NULL DEFAULT 0,
  serial_cutover INTEGER, old_qty REAL, new_qty REAL
);
CREATE TABLE bom_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, assembly TEXT NOT NULL,
  assembly_revision TEXT NOT NULL, component TEXT NOT NULL, component_revision TEXT NOT NULL,
  qty REAL NOT NULL, status TEXT NOT NULL DEFAULT 'RELEASED'
);
CREATE TABLE inventory (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, part_number TEXT NOT NULL,
  revision TEXT NOT NULL, qty_on_hand REAL NOT NULL, location TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE purchase_orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, po_number TEXT NOT NULL,
  part_number TEXT NOT NULL, revision TEXT NOT NULL, qty REAL NOT NULL, status TEXT NOT NULL,
  supplier TEXT NOT NULL, expected_date TEXT
);
CREATE TABLE work_orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, wo_number TEXT NOT NULL,
  assembly TEXT NOT NULL, part_number TEXT NOT NULL, revision TEXT NOT NULL, qty REAL NOT NULL,
  status TEXT NOT NULL, material_issued INTEGER NOT NULL DEFAULT 0, start_date TEXT,
  serial_start INTEGER, serial_end INTEGER, substituted_part TEXT
);
CREATE TABLE quality_docs (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, doc_id TEXT NOT NULL,
  part_number TEXT NOT NULL, revision TEXT NOT NULL, doc_type TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE substitution_rules (
  id INTEGER PRIMARY KEY AUTOINCREMENT, tenant_id TEXT NOT NULL, original_part TEXT NOT NULL,
  substitute_part TEXT NOT NULL, allowed_assembly TEXT NOT NULL, effective_from TEXT
);
"""


def ins(conn, table, **kw):
    cols = ",".join(kw)
    q = ",".join("?" for _ in kw)
    conn.execute(f"INSERT INTO {table} ({cols}) VALUES ({q})", list(kw.values()))


def change(conn, cid, part, old, new, eff="2026-09-10", reason="Engineering revision", severity="normal", use_up=0, serial=None, old_qty=None, new_qty=None):
    ins(conn, "engineering_changes", change_id=cid, tenant_id=TENANT, part_number=part,
        old_revision=old, new_revision=new, effective_date=eff, reason=reason, severity=severity,
        use_up_allowed=use_up, serial_cutover=serial, old_qty=old_qty, new_qty=new_qty)


def seed() -> dict[str, list[str]]:
    if DB.exists():
        DB.unlink()
    conn = sqlite3.connect(DB)
    conn.executescript(SCHEMA)
    gt: dict[str, list[str]] = {}

    # C01: broad stale-revision conflict after a quality-driven change.
    change(conn, "EC-1001", "P-100", "A", "B", reason="Correct hole pattern defect", severity="quality")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-100", assembly_revision="C", component="P-100", component_revision="A", qty=2, status="RELEASED")
    ins(conn, "inventory", tenant_id=TENANT, part_number="P-100", revision="A", qty_on_hand=47, location="A1", status="AVAILABLE")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-1001", part_number="P-100", revision="A", qty=100, status="OPEN", supplier="Apex", expected_date="2026-09-15")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-1001", assembly="ASM-100", part_number="P-100", revision="A", qty=12, status="ACTIVE", material_issued=1, start_date="2026-09-08", serial_start=None, serial_end=None, substituted_part=None)
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="QP-100", part_number="P-100", revision="A", doc_type="INSPECTION_PLAN", status="ACTIVE")
    gt["EC-1001"] = ["bom:ASM-100:stale_revision","inventory:P-100:A:quarantine","po:PO-1001:stale_revision","wo:WO-1001:issued_old_revision","quality:QP-100:stale_revision"]

    # C02: use-up is allowed, but future PO and BOM must be revised.
    change(conn, "EC-1002", "P-200", "C", "D", reason="Cost-down revision", use_up=1)
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-200", assembly_revision="A", component="P-200", component_revision="C", qty=1, status="RELEASED")
    ins(conn, "inventory", tenant_id=TENANT, part_number="P-200", revision="C", qty_on_hand=20, location="B1", status="AVAILABLE")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-2001", part_number="P-200", revision="C", qty=50, status="OPEN", supplier="Beacon", expected_date="2026-09-20")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-2001", assembly="ASM-200", part_number="P-200", revision="C", qty=8, status="RELEASED", material_issued=0, start_date="2026-09-09", serial_start=None, serial_end=None, substituted_part=None)
    gt["EC-1002"] = ["bom:ASM-200:stale_revision","po:PO-2001:stale_revision"]

    # C03: shipped supplier material + active WIP + quality conflict.
    change(conn, "EC-1003", "P-300", "A", "B", eff="2026-08-28", reason="Safety fastener correction", severity="safety")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-3001", part_number="P-300", revision="A", qty=30, status="SHIPPED", supplier="CoreFab", expected_date="2026-08-30")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-3001", assembly="ASM-300", part_number="P-300", revision="A", qty=5, status="ACTIVE", material_issued=1, start_date="2026-08-27", serial_start=None, serial_end=None, substituted_part=None)
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="WI-300", part_number="P-300", revision="A", doc_type="WORK_INSTRUCTION", status="ACTIVE")
    gt["EC-1003"] = ["po:PO-3001:in_transit_old_revision","wo:WO-3001:issued_old_revision","quality:WI-300:stale_revision"]

    # C04: serial-number cutover. One WO is allowed; the other is not.
    change(conn, "EC-1004", "P-400", "B", "C", serial=500, reason="Serial cutover redesign")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-400", assembly_revision="D", component="P-400", component_revision="B", qty=1, status="RELEASED")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-400A", assembly="ASM-400", part_number="P-400", revision="B", qty=5, status="RELEASED", material_issued=0, start_date="2026-09-10", serial_start=450, serial_end=454, substituted_part=None)
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-400B", assembly="ASM-400", part_number="P-400", revision="B", qty=5, status="RELEASED", material_issued=0, start_date="2026-09-10", serial_start=520, serial_end=524, substituted_part=None)
    gt["EC-1004"] = ["bom:ASM-400:stale_revision","wo:WO-400B:post_cutover_old_revision"]

    # C05: quantity changed, revision did not reveal the whole problem.
    change(conn, "EC-1005", "P-500", "A", "B", reason="Add redundant clamp", old_qty=2, new_qty=3)
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-500", assembly_revision="B", component="P-500", component_revision="B", qty=2, status="RELEASED")
    gt["EC-1005"] = ["bom:ASM-500:quantity_mismatch"]

    # C06: substitute allowed only in one assembly; another WO uses it illegally.
    change(conn, "EC-1006", "P-600", "A", "B", reason="Approved substitute transition")
    ins(conn, "substitution_rules", tenant_id=TENANT, original_part="P-600", substitute_part="P-600-S", allowed_assembly="ASM-600A", effective_from="2026-09-01")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-6001", assembly="ASM-600A", part_number="P-600", revision="B", qty=3, status="RELEASED", material_issued=0, start_date="2026-09-12", serial_start=None, serial_end=None, substituted_part="P-600-S")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-6002", assembly="ASM-600B", part_number="P-600", revision="B", qty=4, status="RELEASED", material_issued=0, start_date="2026-09-12", serial_start=None, serial_end=None, substituted_part="P-600-S")
    gt["EC-1006"] = ["substitution:WO-6002:unauthorized"]

    # C07: pre-effective-date old revision is permitted; only quality docs are stale.
    change(conn, "EC-1007", "P-700", "A", "B", eff="2026-10-01", reason="Future drawing cleanup")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-7001", part_number="P-700", revision="A", qty=10, status="OPEN", supplier="Delta", expected_date="2026-09-15")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-7001", assembly="ASM-700", part_number="P-700", revision="A", qty=3, status="RELEASED", material_issued=0, start_date="2026-09-20", serial_start=None, serial_end=None, substituted_part=None)
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="QP-700", part_number="P-700", revision="A", doc_type="INSPECTION_PLAN", status="ACTIVE")
    gt["EC-1007"] = ["quality:QP-700:stale_revision"]

    # C08: immediate defect correction means old stock cannot be consumed.
    change(conn, "EC-1008", "P-800", "A", "B", eff="2026-08-28", reason="Crack-risk correction", severity="quality")
    ins(conn, "inventory", tenant_id=TENANT, part_number="P-800", revision="A", qty_on_hand=120, location="CAGE", status="AVAILABLE")
    gt["EC-1008"] = ["inventory:P-800:A:quarantine"]

    # C09: document-only downstream exposure.
    change(conn, "EC-1009", "P-900", "A", "B", reason="Inspection datum clarification")
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="QP-900", part_number="P-900", revision="A", doc_type="INSPECTION_PLAN", status="ACTIVE")
    gt["EC-1009"] = ["quality:QP-900:stale_revision"]

    # C10: one stale assembly and one correct assembly, plus active WIP.
    change(conn, "EC-1010", "P-1000", "A", "B", reason="Shared component redesign")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-1000A", assembly_revision="A", component="P-1000", component_revision="A", qty=2, status="RELEASED")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-1000B", assembly_revision="A", component="P-1000", component_revision="B", qty=1, status="RELEASED")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-1000", assembly="ASM-1000A", part_number="P-1000", revision="A", qty=6, status="ACTIVE", material_issued=1, start_date="2026-09-11", serial_start=None, serial_end=None, substituted_part=None)
    gt["EC-1010"] = ["bom:ASM-1000A:stale_revision","wo:WO-1000:issued_old_revision"]

    # C11: negative control - everything is synchronized.
    change(conn, "EC-1011", "P-1100", "A", "B", reason="Routine revision")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-1100", assembly_revision="A", component="P-1100", component_revision="B", qty=1, status="RELEASED")
    ins(conn, "inventory", tenant_id=TENANT, part_number="P-1100", revision="B", qty_on_hand=30, location="D1", status="AVAILABLE")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-1100", part_number="P-1100", revision="B", qty=20, status="OPEN", supplier="Eon", expected_date="2026-09-14")
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="QP-1100", part_number="P-1100", revision="B", doc_type="INSPECTION_PLAN", status="ACTIVE")
    gt["EC-1011"] = []

    # C12: challenge case - after-effective stale PO, active issued WIP, old stock, mixed docs.
    change(conn, "EC-1012", "P-1200", "A", "B", reason="Tolerance defect correction", severity="quality")
    ins(conn, "bom_items", tenant_id=TENANT, assembly="ASM-1200", assembly_revision="F", component="P-1200", component_revision="B", qty=2, status="RELEASED")
    ins(conn, "inventory", tenant_id=TENANT, part_number="P-1200", revision="A", qty_on_hand=18, location="MRB", status="AVAILABLE")
    ins(conn, "purchase_orders", tenant_id=TENANT, po_number="PO-1200", part_number="P-1200", revision="A", qty=75, status="OPEN", supplier="ForgeCo", expected_date="2026-09-18")
    ins(conn, "work_orders", tenant_id=TENANT, wo_number="WO-1200", assembly="ASM-1200", part_number="P-1200", revision="A", qty=9, status="ACTIVE", material_issued=1, start_date="2026-09-09", serial_start=None, serial_end=None, substituted_part=None)
    ins(conn, "quality_docs", tenant_id=TENANT, doc_id="QP-1200", part_number="P-1200", revision="B", doc_type="INSPECTION_PLAN", status="ACTIVE")
    gt["EC-1012"] = ["inventory:P-1200:A:quarantine","po:PO-1200:stale_revision","wo:WO-1200:issued_old_revision"]

    conn.commit()
    conn.close()
    GT.write_text(json.dumps(gt, indent=2) + "\n", encoding="utf-8")
    return gt


if __name__ == "__main__":
    result = seed()
    print(f"Seeded {DB} with {len(result)} evaluation cases")
