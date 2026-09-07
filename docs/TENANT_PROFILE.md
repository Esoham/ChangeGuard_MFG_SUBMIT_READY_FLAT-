# Synthetic Tenant Profile — NORTHSTAR-MFG

## Purpose

`NORTHSTAR-MFG` is a completely fictional manufacturing tenant created only for the ChangeGuard MFG hackathon demo and evaluation. It is not based on any private company dataset, customer record, supplier list, drawing, ERP export, or employer information.

## Business profile

- Industry: configurable commercial equipment manufacturing
- Operating model: engineer-to-order / configure-to-order mix
- Plant size: small-to-midsize manufacturer
- Core functions represented: Engineering, Production Planning, Inventory, Purchasing, Quality, Receiving
- Systems represented: PLM/engineering-change records, ERP/BOM records, inventory, POs, work orders, and quality documents

## Why this tenant is realistic enough for the hackathon

Engineering-change risk appears when several records must agree at the same time. A single change can touch:

- a component revision on a released BOM;
- revision-controlled inventory already on hand;
- material already committed on purchase orders;
- work orders that may or may not have material issued;
- inspection plans or work instructions;
- effectivity dates, serial-number cutovers, use-up rules, or approved substitutes.

The tenant therefore contains only the minimum fields required to demonstrate these interactions clearly and reproducibly.

## Data domains

### Engineering changes
Defines the trusted change intent: part, old revision, new revision, effectivity, severity, use-up policy, optional serial cutover, and optional quantity change.

### BOM
Represents where-used and released component revision/quantity.

### Inventory
Represents revision-controlled on-hand stock by location and status.

### Purchase orders
Represents supplier commitments, status, expected date, and ordered revision.

### Work orders
Represents production exposure, including whether material has already been issued and optional serial ranges.

### Quality documents
Represents inspection plans/work instructions tied to a component revision.

### Substitution rules
Represents assembly-specific authorization for alternate parts and effectivity.

## Design constraint

The demo tenant is intentionally small enough for a judge to understand in minutes, but interconnected enough that a one-prompt baseline can miss important cross-system contradictions.
