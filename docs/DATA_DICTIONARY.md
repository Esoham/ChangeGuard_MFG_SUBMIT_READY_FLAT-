# Synthetic manufacturing data dictionary

All records include `tenant_id`. The seeded tenant is `NORTHSTAR-MFG`.

## engineering_changes
Approved change header: part, old/new revision, effectivity, severity, use-up policy, optional serial cutover, and optional old/new BOM quantity.

## bom_items
Released where-used structure: assembly, component, component revision, and required quantity.

## inventory
On-hand revision-controlled stock by location and status.

## purchase_orders
Supplier commitments with revision, quantity, status, supplier, and expected date.

## work_orders
Production exposure with assembly, component revision, quantity, status, material-issued flag, start date, optional serial range, and optional substituted part.

## quality_docs
Active inspection plans and work instructions with revision control.

## substitution_rules
Allowed substitute part by assembly and effective date.

The database exists to demonstrate reconciliation behavior; it is not intended to model every ERP/PLM field.
