# Agent Contracts

ChangeGuard uses a small number of purposeful agent stages. Agents are not allowed to become the source of manufacturing truth.

## 1. Change Interpreter

### Goal
Convert the engineering-change record into a normalized, typed change specification.

### Trusted inputs
- Engineering change record
- Tenant identifier

### Output
- Part number
- Old revision
- New revision
- Effective date
- Severity
- Use-up policy
- Optional serial cutover
- Optional quantity change

### Must not
- Query arbitrary tenants
- Invent missing effectivity
- Decide release readiness
- Modify any source data

### Failure behavior
If a required field is absent or contradictory, return `NEEDS_REVIEW` with the missing/ambiguous fields.

---

## 2. Evidence Source Selector

### Goal
Choose the minimum evidence domains needed to investigate the change.

### Available read-only domains
- BOM / where-used
- Inventory
- Purchase orders
- Work orders / WIP
- Quality documents
- Substitution rules

### Agentic behavior
In dynamic mode, the model selects tools iteratively based on observations. In offline mode, a transparent deterministic policy selects evidence so evaluation is reproducible.

### Must not
- Receive write tools
- Change tenant or part identity from model text
- Skip evidence required by a high-severity change merely to reduce tool calls

### Stopping condition
Stop when either:
1. all evidence domains required by the current change/rules have been checked, or
2. the maximum tool budget is reached, in which case the result must contain an uncertainty warning.

---

## 3. Impact & Reconciliation Investigator

### Goal
Compare trusted records and identify critical downstream consequences or contradictions.

### Core rule families
- Revision mismatch
- Post-effectivity old-revision PO
- Old-revision WIP with material issued
- Old-revision inventory disposition
- Valid use-up exception
- Serial-number cutover
- BOM quantity mismatch
- Quality-document revision mismatch
- Unauthorized substitute
- Assembly-specific substitute authorization

### Output per finding
- Stable finding id
- Severity
- Human-readable explanation
- Evidence ids
- Rule used
- Confidence / uncertainty flag

### Must not
- Treat every stale record as a defect
- Ignore use-up/effectivity/substitution exceptions
- Make a claim without evidence ids

---

## 4. Disposition Planner

### Goal
Turn verified findings into safe, non-executing recommendations.

### Example dispositions
- Review active WIP
- Convert unreleased work order to new revision
- Supplier / PO review
- Quarantine or disposition old-revision inventory
- Update quality document
- Apply approved use-up rule
- Human engineering decision required

### Safety rule
Every consequential disposition is a proposal. The system exposes no execution tool.

---

## 5. Independent Verifier

### Goal
Challenge the packet before the user sees it.

### Checks
- Every critical finding has valid evidence
- Evidence points to the trusted tenant/change
- No duplicate finding ids
- No unsupported action claims
- Human approval is required for consequential dispositions
- Release-readiness result matches unresolved critical findings
- Uncertainty is surfaced rather than hidden

### Output
- `PASS`
- `PASS_WITH_WARNINGS`
- `FAIL`

### Failure behavior
A verifier `FAIL` forces the final release result to `HOLD` and explains why verification failed.

---

# Shared engineering rules

1. **LLM = interpretation / planning / tool selection.**
2. **Tools = operational truth.**
3. **Rules = effectivity and exception logic.**
4. **Verifier = evidence and safety gate.**
5. **Human = consequential decision authority.**

This division is the core of the project's agentic engineering story.
