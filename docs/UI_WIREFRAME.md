# UI Wireframe — Hackathon Demo

The interface should feel like a manufacturing review workstation, not a generic chatbot.

## Screen 1 — Change Review

```text
+--------------------------------------------------------------+
| ChangeGuard MFG                              NORTHSTAR-MFG    |
| Agentic Engineering Change Reconciliation                   |
+--------------------------------------------------------------+
| Engineering Change: [ EC-1012 v ]      [ Analyze Change ]   |
+--------------------------------------------------------------+
| CHANGE SUMMARY                                               |
| Part: P-1200       Rev A -> Rev B       Effective: 2026-09-10|
| Severity: HIGH     Use-up: NO                                |
+--------------------------------------------------------------+
| RELEASE READINESS                                            |
|                         HOLD                                 |
|                  3 critical conflicts                        |
+--------------------------------------------------------------+
| CRITICAL FINDINGS                                            |
| 1. Inventory: 18 x Rev A still available                    |
|    Evidence: INV-...                         [View evidence]  |
|    Proposed action: disposition / quarantine review          |
|                                                              |
| 2. Purchasing: PO-1200 orders 75 x Rev A after effectivity  |
|    Evidence: PO-1200                         [View evidence]  |
|    Proposed action: supplier / PO review                     |
|                                                              |
| 3. Production: WO-1200 has Rev A already issued             |
|    Evidence: WO-1200                         [View evidence]  |
|    Proposed action: human WIP disposition                    |
+--------------------------------------------------------------+
| VERIFIED SYNCHRONIZED RECORDS                                |
| [✓] Released BOM already Rev B                               |
| [✓] Quality document already Rev B                           |
+--------------------------------------------------------------+
| VERIFIER: PASS                                               |
| Every critical claim is evidence-backed.                     |
+--------------------------------------------------------------+
| [Export Review Packet]    [Human Review Complete]            |
+--------------------------------------------------------------+
```

## Screen 2 — Evidence drawer

When the user selects **View evidence**, show the exact synthetic source row(s), not model prose alone.

Recommended fields:
- source domain
- source record id
- current revision
- status
- quantity
- date / effectivity context
- why this source supports the finding

## Screen 3 — Agent trajectory

A compact expandable panel:

```text
Change Interpreter
  -> normalized EC-1012
Evidence Selector
  -> requested Inventory, Purchasing, Work Orders, BOM, Quality
Investigator
  -> found 3 conflicts; confirmed 2 synchronized records
Disposition Planner
  -> proposed 3 human-controlled actions
Verifier
  -> PASS
```

Detailed tool observations should be available behind an expander for judges who want technical depth.

## Screen 4 — Evaluation

Show one compact comparison chart/table:

- Baseline
- Cross-system scan
- Effectivity-aware
- Final

Primary emphasis: Critical Impact Recall.

## Visual rules

- No chat bubbles as the main interface
- READY/HOLD must be visually dominant
- Evidence must be one click away
- Keep dense manufacturing data in tables, not paragraphs
- Never imply an action was executed
- Use plain industrial language rather than AI marketing language

## Implemented demo surface

The Streamlit prototype now mirrors this wireframe with a dominant READY/HOLD banner, verifier status, conflict cards, exact source-record expanders, human-controlled recommendations, trajectory tabs, and downloadable Markdown/JSON review packets. A static browser mockup is included at `docs/ui_mockup.html` for visual review without running Streamlit.
