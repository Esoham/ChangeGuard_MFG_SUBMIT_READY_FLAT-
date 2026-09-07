# Security and safety boundaries

- The bundled database is entirely synthetic.
- No credentials belong in the repository; use environment variables.
- Runtime manufacturing tools are read-only.
- Dynamic model tool arguments are allow-listed and identity is pinned to the trusted change record.
- The model has no function for releasing jobs, editing purchase orders, changing BOMs, quarantining inventory, or approving changes.
- Every recommended consequential action is marked `requires_human_approval=true`.
- A qualified human reviewer remains responsible for release/disposition decisions.
