# ChangeGuard MFG — Architecture

## System goal

Before an engineering change is released, determine whether downstream manufacturing records are synchronized enough to proceed safely.

```mermaid
flowchart LR
    A[Engineering Change] --> B[Change Interpreter]
    B --> C[Evidence Source Selector]
    C --> D1[BOM Tool]
    C --> D2[Inventory Tool]
    C --> D3[Purchasing Tool]
    C --> D4[Production / WIP Tool]
    C --> D5[Quality Tool]
    C --> D6[Effectivity / Substitution Rules]
    D1 --> E[Impact & Reconciliation Investigator]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    E --> F[Disposition Planner]
    F --> G[Independent Verifier]
    G --> H{Release Readiness}
    H -->|READY| I[Human Review / Release Decision]
    H -->|HOLD| I
```

## Design principle

**LLM = reasoning and tool selection.**  
**Deterministic tools = manufacturing truth.**  
**Verifier = evidence and safety gate.**  
**Human = final authority.**

The model is not the system of record and receives no production write tools.

## Agent responsibilities

### 1. Change Interpreter
Normalizes the engineering change into a structured record: part, old/new revision, effectivity, quantity changes, severity, use-up policy, and any special conditions.

### 2. Evidence Source Selector
Chooses which read-only manufacturing evidence domains need inspection. Offline mode uses a transparent full-coverage policy for reproducibility; optional dynamic mode can use model-directed tool selection.

### 3. Impact & Reconciliation Investigator
Cross-checks BOM, inventory, purchase orders, work orders/WIP, quality documents, effectivity, serial cutover, use-up, and substitution rules. It produces evidence-backed conflict IDs.

### 4. Disposition Planner
Turns verified conflicts into proposed human actions such as supplier review, controlled WIP review, quarantine/disposition review, or document update.

### 5. Independent Verifier
Rejects unsupported findings, broken evidence references, duplicate findings, and consequential recommendations that bypass human approval.

## Safety boundary

ChangeGuard MFG can recommend actions but cannot execute them. It does not release work orders, edit purchase orders, quarantine inventory, modify BOMs, or change quality records.
