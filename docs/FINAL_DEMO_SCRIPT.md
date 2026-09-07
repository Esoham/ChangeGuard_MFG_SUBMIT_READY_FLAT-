# ChangeGuard MFG — Final 5-Minute Demo Script

Target runtime: 4:15–4:45, leaving margin under the five-minute limit.

## 0:00–0:30 — Problem

"An engineering change can be approved while the rest of the factory is still out of sync. A BOM may be correct while old inventory remains available, a supplier is still shipping the superseded revision, WIP already has old material issued, or quality documentation is stale. Reviewers must manually reconcile those records before release."

Show the ChangeGuard home screen.

## 0:30–0:55 — Baseline

"Our baseline is a simple dated PO/work-order check. On the same 12 synthetic manufacturing cases it reaches only 22.7% critical-impact recall. That told us the problem is not just open orders — the evidence is spread across the plant."

Briefly show the Evaluation tab.

## 0:55–2:20 — Live challenge case: EC-1012

Select **EC-1012** and click **Analyze release readiness**.

Say:

"At first glance this change looks safe because the released BOM and quality plan are already at Rev B. ChangeGuard continues across the rest of the evidence."

Show the result:

- **HOLD**
- **HIGH risk**
- **3 critical conflicts**
- **Verifier: PASS**

Walk through the three findings:

1. 18 Rev-A units remain available with no use-up authorization.
2. PO-1200 still commits 75 Rev-A units after effectivity.
3. WO-1200 already has Rev-A material issued to active production.

Open one Source Evidence item so the judge sees that the conclusion points to an actual record rather than model memory.

## 2:20–2:55 — Human control

Open **Human actions**.

"ChangeGuard proposes dispositions, but it cannot execute ERP, supplier, inventory, production, or quality-system changes. Every consequential action stays with a qualified reviewer."

Point to the no-write / human-approval language.

## 2:55–3:25 — Verifier failure demonstration

Show the included injected-fault trajectory or screenshot.

"We also deliberately injected an unsafe recommendation with missing evidence and no approval gate. The independent verifier rejects it. So PASS is not decorative — the verifier can fail the workflow."

## 3:25–3:55 — READY control case

Select the included fully synchronized negative-control engineering change and run it.

"ChangeGuard does not default to HOLD. When the records are synchronized and no critical exception exists, the system returns READY."

Do not spend more than 30 seconds here.

## 3:55–4:30 — Measured improvement

Return to **Evaluation**.

Explain the progression:

- Baseline: 22.7% recall
- Cross-system scan: 86.4% recall, but more false holds
- Add effectivity/use-up: precision improves to 90.5%
- Final exception-aware workflow: 100% precision/recall on the included 12-case synthetic benchmark

Say explicitly:

"These numbers are only for our included synthetic benchmark; they are not a production-accuracy claim."

## 4:30–4:50 — Architecture + hot take

Show the architecture diagram.

"The main lesson was that adding more autonomous agents was not the winning move. Reliability improved when the agent received deterministic manufacturing tools, explicit exception logic, and independent verification."

Close with:

> **Manufacturing agents should connect and challenge evidence, not become the system of record.**
