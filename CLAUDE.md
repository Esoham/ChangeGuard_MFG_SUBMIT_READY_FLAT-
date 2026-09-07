# ChangeGuard MFG project contract

## Goal
Build a small, testable agentic manufacturing system that determines whether an engineering change is safe to release across BOM, inventory, purchasing, production, substitutions, and quality documentation.

## Non-negotiable engineering rules
- Prefer simple, composable Python over framework-heavy abstractions.
- Keep manufacturing truth in deterministic tools and SQLite, not in model memory.
- LLMs may interpret, select tools, and propose; they may not invent ERP state.
- Never expose write/approval tools to the model in this hackathon build.
- Every consequential recommendation requires explicit human approval.
- Every finding must include a source record, expected value, observed value, and stable impact id.
- Use Pydantic at agent boundaries.
- Keep prompts/model adapters isolated under `app/llm/`.
- Keep business rules outside UI code.
- Do not hard-code evaluation answers into the workflow.
- Run `pytest -q` and `python evals/run_evaluation.py` after changes.

## Code style
- Python 3.11+
- Type hints on public functions.
- Small functions/classes with domain names, not generic "manager/helper" names.
- No hidden side effects.
- Read-only DB tools by default.
- Trace each agent decision and tool observation.
