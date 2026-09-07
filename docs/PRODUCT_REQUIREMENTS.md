# Product Requirements — ChangeGuard MFG

## One-sentence product definition

ChangeGuard MFG is an agentic engineering-change reconciliation assistant that determines whether disconnected manufacturing records are synchronized enough to release a change safely.

## Problem

An engineering change may be approved while stale revision or quantity information remains in ERP/BOM data, inventory, purchasing, WIP, or quality documents. A reviewer must manually inspect several systems and apply effectivity and exception rules before deciding whether production can proceed.

## Intended users

Primary:
- Manufacturing engineer
- Production planner / production control specialist
- Quality engineer
- Engineering change coordinator

Secondary:
- Buyer / purchasing specialist
- Inventory control specialist
- Manufacturing supervisor

## User job-to-be-done

> "Before I release this engineering change, show me every critical downstream conflict, prove each one with source evidence, tell me what requires human disposition, and do not change production systems on my behalf."

## Product outcome

The final packet must answer:

1. Is the change **READY** or **HOLD**?
2. What critical conflicts were found?
3. What evidence supports each conflict?
4. Which records are already synchronized?
5. What disposition is proposed?
6. Which items require human judgment?
7. Did independent verification pass?

## In scope for the hackathon

- Structured engineering-change input
- Read-only BOM, inventory, purchasing, work-order, quality, and substitution evidence
- Effectivity / use-up / serial cutover / quantity-change logic
- Agent-directed evidence selection
- Cross-system reconciliation
- Proposed dispositions
- Independent verification
- Human approval checkpoint
- Reproducible synthetic benchmark
- Representative agent trajectories

## Explicitly out of scope

- Writing back to ERP/PLM
- Automatically releasing or stopping work orders
- Automatically changing POs
- Automatically quarantining inventory
- Supplier email sending
- Autonomous quality acceptance
- Real customer/company data
- Production deployment claims

## Functional requirements

### FR-1 — Change normalization
The system must normalize the change into a typed structure containing trusted identity and effectivity fields.

### FR-2 — Evidence selection
The agent may select which evidence domains to inspect. A reproducible offline policy must also exist.

### FR-3 — Trusted read-only tools
All operational truth must come from deterministic, read-only tools. Model-generated identity arguments must be validated or replaced with trusted values.

### FR-4 — Reconciliation
The system must detect critical conflicts across revision, quantity, effectivity, WIP, purchasing, inventory, quality, and authorized substitution rules.

### FR-5 — Disposition proposal
Every critical finding must map to a proposed human-controlled disposition such as review, hold, use-up, convert, quarantine, rework, supplier review, or document update.

### FR-6 — Evidence traceability
Every critical finding must include stable evidence identifiers that point to the source records used.

### FR-7 — Independent verification
A verifier must reject or warn on unsupported claims, invalid evidence references, duplicate findings, or missing human approval gates.

### FR-8 — Release readiness
The final output must be deterministic at the decision level: unresolved critical conflicts result in `HOLD`; no unresolved critical conflicts result in `READY`.

### FR-9 — Trajectory capture
Representative executions must capture agent stage, tool calls, tool observations, decisions, and checkpoints for the submission.

### FR-10 — Reproducibility
A judge must be able to run the final solution, baseline, tests, and evaluation from a clean environment without requiring a paid API key.

## Quality requirements

- Clear enough to understand without manufacturing software expertise
- No hidden write actions
- No invented ERP truth
- Same cases for baseline and final evaluation
- Explicit uncertainty when evidence is insufficient
- Synthetic-data limitation stated everywhere results are shown

## Definition of done for hackathon submission

ChangeGuard is submission-ready when:

- the end-to-end challenge case runs from clean setup;
- the baseline and final system run on all evaluation cases;
- metrics are regenerated from code and saved;
- at least one difficult exception case is demonstrated;
- trajectories are captured;
- the README and reproduction guide work from a clean clone;
- the demo UI tells the story in under five minutes;
- the video shows problem, baseline, execution, measured improvement, changelog, and one removed/revised experiment.
