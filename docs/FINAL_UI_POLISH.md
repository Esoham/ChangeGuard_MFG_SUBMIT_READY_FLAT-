# Final UI Polish — Competition Pass

Do not add major features. The goal is faster judge comprehension.

## Priority 1 — Status hierarchy

Make **READY / HOLD** the most visually dominant element on the page. Pair it with risk and critical-conflict count in the same visual block.

Recommended copy:

- `HOLD — 3 critical conflicts · HIGH risk`
- `READY — no critical release conflicts detected`

## Priority 2 — Finding cards

Each finding should scan in this order:

1. Domain label: Inventory / Purchasing / Production / BOM / Quality
2. Human-readable issue title
3. Why it matters
4. Expected vs observed
5. Evidence ID in smaller text or an expander
6. Proposed human disposition

Avoid putting long evidence IDs in a narrow right-hand column.

## Priority 3 — Verifier summary

Instead of only `PASS`, show a compact explanation such as:

- `3/3 critical claims supported by source evidence`
- `3/3 consequential actions retain human approval`

For a failure, surface the exact warning.

## Priority 4 — Human actions

Use action-oriented labels:

- Supplier Review Required
- Production Hold Review
- Inventory Disposition Review
- Quality Document Update Required
- BOM Revision Correction Required

Keep the disclaimer visible:

> Proposed dispositions only. ChangeGuard has no production write tools.

## Priority 5 — READY case

The READY state should not look empty or unfinished. Show:

- READY
- Verifier PASS
- 0 critical conflicts
- A short list of synchronized domains
- `No production writes performed`

## Priority 6 — Demo readability

Test at the actual laptop resolution used for recording. Ensure:

- No horizontal clipping
- No evidence IDs overflow
- Main status is visible without scrolling
- Evaluation table fits cleanly
- Browser zoom is 100% or a consistent value
