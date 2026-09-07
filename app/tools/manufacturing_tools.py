from __future__ import annotations

from datetime import date
from pathlib import Path

from app.tools.database import connect, row, rows, DEFAULT_DB


class ManufacturingTools:
    """Read-only deterministic tools. The agent may choose tools; SQL determines facts."""

    def __init__(self, db_path: str | Path = DEFAULT_DB):
        self.db_path = db_path

    def get_change(self, change_id: str) -> dict:
        with connect(self.db_path) as conn:
            result = row(conn, "SELECT * FROM engineering_changes WHERE change_id=?", [change_id])
        if not result:
            raise KeyError(f"Unknown change_id: {change_id}")
        return result

    def where_used(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM bom_items WHERE tenant_id=? AND component=?", [tenant_id, part_number])

    def get_inventory(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM inventory WHERE tenant_id=? AND part_number=?", [tenant_id, part_number])

    def get_purchase_orders(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM purchase_orders WHERE tenant_id=? AND part_number=?", [tenant_id, part_number])

    def get_work_orders(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM work_orders WHERE tenant_id=? AND part_number=?", [tenant_id, part_number])

    def get_quality_docs(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM quality_docs WHERE tenant_id=? AND part_number=?", [tenant_id, part_number])

    def get_substitution_rules(self, tenant_id: str, part_number: str) -> list[dict]:
        with connect(self.db_path) as conn:
            return rows(conn, "SELECT * FROM substitution_rules WHERE tenant_id=? AND original_part=?", [tenant_id, part_number])

    @staticmethod
    def is_post_effective(record_date: str | None, effective_date: str) -> bool:
        if not record_date:
            return True
        return date.fromisoformat(record_date) >= date.fromisoformat(effective_date)
