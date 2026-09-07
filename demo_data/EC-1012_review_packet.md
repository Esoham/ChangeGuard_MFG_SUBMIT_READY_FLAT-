# ChangeGuard MFG — Release Readiness Packet

**Engineering change:** EC-1012
**Tenant:** NORTHSTAR-MFG
**Part:** P-1200
**Revision:** A → B
**Effective date:** 2026-09-10
**Reason:** Tolerance defect correction
**Severity:** QUALITY
**Use-up allowed:** NO

## Release decision

**HOLD** — Risk: **HIGH**
Critical conflicts: **3**

## Evidence-backed conflicts

### 1. Inventory — P-1200@MRB

18.0 unit(s) of superseded Rev A remain available; use-up is not allowed.

- Impact ID: `inventory:P-1200:A:quarantine`
- Expected: `Rev B or controlled disposition`
- Observed: `Rev A / AVAILABLE`
- Confidence: 100%
- Source record: `{'id': 5, 'tenant_id': 'NORTHSTAR-MFG', 'part_number': 'P-1200', 'revision': 'A', 'qty_on_hand': 18.0, 'location': 'MRB', 'status': 'AVAILABLE'}`

### 2. PurchaseOrder — PO-1200

PO-1200 commits 75.0 unit(s) of Rev A with status OPEN after the change becomes effective.

- Impact ID: `po:PO-1200:stale_revision`
- Expected: `B`
- Observed: `A`
- Confidence: 100%
- Source record: `{'id': 6, 'tenant_id': 'NORTHSTAR-MFG', 'po_number': 'PO-1200', 'part_number': 'P-1200', 'revision': 'A', 'qty': 75.0, 'status': 'OPEN', 'supplier': 'ForgeCo', 'expected_date': '2026-09-18'}`

### 3. WorkOrder — WO-1200

WO-1200 has old-revision material issued to production.

- Impact ID: `wo:WO-1200:issued_old_revision`
- Expected: `B`
- Observed: `A`
- Confidence: 100%
- Source record: `{'id': 10, 'tenant_id': 'NORTHSTAR-MFG', 'wo_number': 'WO-1200', 'assembly': 'ASM-1200', 'part_number': 'P-1200', 'revision': 'A', 'qty': 9.0, 'status': 'ACTIVE', 'material_issued': 1, 'start_date': '2026-09-09', 'serial_start': None, 'serial_end': None, 'substituted_part': None}`

## Proposed human actions

- **Proposed:** Quarantine or disposition P-1200@MRB before release.
  - Rationale: 18.0 unit(s) of superseded Rev A remain available; use-up is not allowed.
  - Evidence: `inventory:P-1200:A:quarantine`
  - Human approval required: **YES**
- **Proposed:** Review supplier commitment PO-1200; revise, return, or approve deviation.
  - Rationale: PO-1200 commits 75.0 unit(s) of Rev A with status OPEN after the change becomes effective.
  - Evidence: `po:PO-1200:stale_revision`
  - Human approval required: **YES**
- **Proposed:** Place WO-1200 on controlled review before continuing production.
  - Rationale: WO-1200 has old-revision material issued to production.
  - Evidence: `wo:WO-1200:issued_old_revision`
  - Human approval required: **YES**

## Independent verifier

**PASS**
All findings are source-backed, uniquely identified, and all consequential recommendations remain human-controlled.

## Agent trajectory

| Step | Agent | Decision | Tool | Result |
|---:|---|---|---|---|
| 1 | Change Interpreter | Normalize EC-1012: P-1200 Rev A→B, effective 2026-09-10. | get_change | severity=quality; use_up_allowed=False |
| 2 | Evidence Source Selector | Offline reproducibility mode selects the complete read-only evidence set. | deterministic policy | where_used, get_inventory, get_purchase_orders, get_work_orders, get_quality_docs, get_substitution_rules |
| 3 | Impact & Reconciliation Investigator | Check every released BOM that uses the changed part. | where_used | 1 BOM row(s) found |
| 4 | Impact & Reconciliation Investigator | Check revision-controlled on-hand inventory and disposition rules. | get_inventory | 1 inventory row(s) found |
| 5 | Impact & Reconciliation Investigator | Check open and in-transit supplier commitments against effectivity. | get_purchase_orders | 1 purchase-order row(s) found |
| 6 | Impact & Reconciliation Investigator | Check production orders, issued material, serial effectivity, and substitutions. | get_work_orders | 1 work-order row(s) found |
| 7 | Impact & Reconciliation Investigator | Check active inspection and work-instruction revisions. | get_quality_docs | 1 quality document row(s) found |
| 8 | Disposition Planner | Convert 3 verified conflict(s) into a human-controlled release decision. | — | release_status=HOLD; risk=HIGH; recommendations=3 |
| 9 | Independent Verifier | Challenge every finding for source support, uniqueness, and approval safety. | evidence_validation | PASS |

---
Generated: 2026-08-28T18:36:23+00:00

> ChangeGuard MFG is a decision-support prototype. It does not execute ERP, PLM, supplier, inventory, production, or quality-system changes.
