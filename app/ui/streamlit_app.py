from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import streamlit as st

from app.orchestration.workflow import ChangeGuardWorkflow
from app.reporting import report_to_markdown
from app.tools.database import DEFAULT_DB

ROOT = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="ChangeGuard MFG", page_icon="CG", layout="wide")

st.markdown(
    """
    <style>
    .block-container {max-width: 1220px; padding-top: 1.7rem; padding-bottom: 3rem;}
    .cg-eyebrow {font-size:.78rem; letter-spacing:.12em; font-weight:700; opacity:.65; text-transform:uppercase;}
    .cg-title {font-size:2rem; font-weight:760; margin:.15rem 0 .15rem 0;}
    .cg-subtitle {opacity:.72; margin-bottom:1.2rem;}
    .cg-card {border:1px solid rgba(128,128,128,.28); border-radius:12px; padding:1rem 1.1rem; margin:.35rem 0 .7rem 0;}
    .cg-status-card {border:2px solid rgba(180,55,55,.42); border-radius:14px; padding:1.15rem 1.25rem; margin:.35rem 0 .7rem 0;}
    .cg-hold {font-size:2.65rem; font-weight:850; letter-spacing:.09em; line-height:1;}
    .cg-ready {font-size:2.65rem; font-weight:850; letter-spacing:.09em; line-height:1;}
    .cg-impact {font-size:.78rem; font-weight:700; text-transform:uppercase; letter-spacing:.06em; opacity:.72; margin-bottom:.15rem;}
    .cg-evidence-id {font-size:.77rem; opacity:.68; overflow-wrap:anywhere; margin-top:.35rem;}
    .cg-label {font-size:.74rem; text-transform:uppercase; letter-spacing:.09em; opacity:.65; font-weight:700;}
    .cg-value {font-size:1.05rem; font-weight:650; margin-top:.15rem;}
    .cg-note {font-size:.88rem; opacity:.72;}
    div[data-testid="stMetricValue"] {font-size:1.55rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

with sqlite3.connect(DEFAULT_DB) as conn:
    conn.row_factory = sqlite3.Row
    change_rows = [dict(r) for r in conn.execute("SELECT * FROM engineering_changes ORDER BY change_id")]

change_ids = [r["change_id"] for r in change_rows]
change_lookup = {r["change_id"]: r for r in change_rows}

st.markdown('<div class="cg-eyebrow">NORTHSTAR-MFG · Engineering Change Control</div>', unsafe_allow_html=True)
st.markdown('<div class="cg-title">ChangeGuard MFG</div>', unsafe_allow_html=True)
st.markdown('<div class="cg-subtitle">Agentic engineering-change reconciliation across BOM, inventory, purchasing, production, and quality.</div>', unsafe_allow_html=True)

controls = st.columns([3, 1])
with controls[0]:
    change_id = st.selectbox("Engineering change", change_ids, index=change_ids.index("EC-1012") if "EC-1012" in change_ids else len(change_ids) - 1)
with controls[1]:
    st.write("")
    st.write("")
    analyze = st.button("Analyze release readiness", type="primary", use_container_width=True)

selected = change_lookup[change_id]
summary_cols = st.columns(5)
summary_values = [
    ("Part", selected["part_number"]),
    ("Revision", f'{selected["old_revision"]} → {selected["new_revision"]}'),
    ("Effective", selected["effective_date"]),
    ("Severity", selected["severity"].upper()),
    ("Use-up", "YES" if selected["use_up_allowed"] else "NO"),
]
for col, (label, value) in zip(summary_cols, summary_values):
    with col:
        st.markdown(f'<div class="cg-card"><div class="cg-label">{label}</div><div class="cg-value">{value}</div></div>', unsafe_allow_html=True)

if "cg_report" not in st.session_state or st.session_state.get("cg_change_id") != change_id:
    st.session_state.cg_report = None

if analyze:
    st.session_state.cg_report = ChangeGuardWorkflow().run(change_id)
    st.session_state.cg_change_id = change_id

report = st.session_state.cg_report
if report is None:
    st.info("Select an engineering change and run the release-readiness analysis. EC-1012 is the showcase challenge case.")
    st.stop()

st.divider()
left, right = st.columns([2.2, 1])
with left:
    status_class = "cg-hold" if report.release_status.value == "HOLD" else "cg-ready"
    st.markdown(
        f'<div class="cg-status-card"><div class="cg-label">Release readiness</div><div class="{status_class}">{report.release_status.value}</div><div class="cg-note"><strong>{len(report.evidence)} critical conflict(s)</strong> · risk <strong>{report.risk_level.value}</strong></div></div>',
        unsafe_allow_html=True,
    )
with right:
    verifier_text = "PASS" if not report.verifier_warnings else "WARN"
    st.markdown(
        f'<div class="cg-card"><div class="cg-label">Independent verifier</div><div class="cg-value">{verifier_text}</div><div class="cg-note">Evidence integrity + human-approval gate</div></div>',
        unsafe_allow_html=True,
    )

tab_summary, tab_evidence, tab_actions, tab_trajectory, tab_eval, tab_export = st.tabs(
    ["Critical findings", "Source evidence", "Human actions", "Agent trajectory", "Evaluation", "Export packet"]
)

with tab_summary:
    if not report.evidence:
        st.success("No critical cross-system conflicts were found in the inspected evidence domains.")
    for idx, item in enumerate(report.evidence, 1):
        with st.container(border=True):
            st.markdown(f'<div class="cg-impact">Finding #{idx} · {item.source_type}</div>', unsafe_allow_html=True)
            st.markdown(f"**{item.source_key}**")
            st.write(item.finding)
            a, b = st.columns(2)
            a.caption(f"Expected: {item.expected}")
            b.caption(f"Observed: {item.observed}")
            st.markdown(f'<div class="cg-evidence-id">Evidence ID: <code>{item.impact_id}</code></div>', unsafe_allow_html=True)

with tab_evidence:
    st.caption("Exact synthetic source records used to support each conflict. Model prose is never treated as manufacturing truth.")
    for item in report.evidence:
        with st.expander(f"{item.source_type} · {item.source_key} — {item.impact_id}"):
            st.json(item.source_record)
            st.markdown(f"**Why it matters:** {item.finding}")

with tab_actions:
    st.warning("Proposed dispositions only. ChangeGuard has no write tools and cannot execute ERP, supplier, inventory, production, or quality-system changes.")
    if not report.recommendations:
        st.write("No consequential action is proposed.")
    for idx, rec in enumerate(report.recommendations, 1):
        with st.container(border=True):
            action_label = "Human disposition required"
            action_lower = rec.action.lower()
            if "supplier" in action_lower or "po-" in action_lower:
                action_label = "Supplier review required"
            elif "work order" in action_lower or "wo-" in action_lower or "production" in action_lower:
                action_label = "Production hold review"
            elif "quality" in action_lower or "document" in action_lower:
                action_label = "Quality document update required"
            elif "quarantine" in action_lower or "inventory" in action_lower:
                action_label = "Inventory disposition required"
            st.markdown(f'<div class="cg-impact">{action_label}</div>', unsafe_allow_html=True)
            st.markdown(f"**{idx}. {rec.action}**")
            st.write(rec.rationale)
            st.caption(f"Evidence: {', '.join(rec.evidence_ids)} · Human approval required")

with tab_trajectory:
    st.caption("Representative decision/tool trajectory. This records observable agent decisions and tool results, not hidden chain-of-thought.")
    for t in report.trace:
        with st.expander(f"Step {t.step} · {t.agent}", expanded=t.step <= 2):
            st.markdown(f"**Decision:** {t.decision}")
            st.markdown(f"**Tool / control:** `{t.tool or 'None'}`")
            st.markdown(f"**Result:** {t.result_summary or 'None'}")
    if report.verifier_warnings:
        st.warning("\n".join(report.verifier_warnings))
    else:
        st.success("Verifier PASS — findings are source-backed and recommendations retain a human approval gate.")

with tab_eval:
    st.caption("Frozen synthetic benchmark. Same 12 cases and ground truth are used across every stage.")
    eval_path = ROOT / "evals" / "changelog_results.json"
    if eval_path.exists():
        raw = json.loads(eval_path.read_text(encoding="utf-8"))
        labels = {
            "baseline_direct_script": "Baseline",
            "iteration_1_cross_system_scan": "Cross-system scan",
            "iteration_2_effectivity_rules": "+ Effectivity / use-up",
            "final_exception_aware_agent": "Final ChangeGuard",
        }
        rows = []
        for key, metrics in raw.items():
            rows.append({
                "Stage": labels.get(key, key),
                "Precision": f"{metrics['precision']:.1%}",
                "Critical Impact Recall": f"{metrics['recall']:.1%}",
                "F1": f"{metrics['f1']:.1%}",
                "Exact-case Accuracy": f"{metrics['exact_case_accuracy']:.1%}",
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)
        st.info("These results are limited to the included synthetic benchmark; they are not a production-accuracy claim.")
    else:
        st.warning("Evaluation output is missing. Run `python -m evals.run_changelog_evaluation`.")

with tab_export:
    packet = report_to_markdown(report)
    st.markdown("Create an auditable review packet for the human change coordinator or hackathon judge.")
    st.download_button(
        "Download Markdown review packet",
        data=packet,
        file_name=f"{report.change.change_id}_changeguard_review.md",
        mime="text/markdown",
        use_container_width=True,
    )
    st.download_button(
        "Download JSON report",
        data=report.model_dump_json(indent=2),
        file_name=f"{report.change.change_id}_changeguard_report.json",
        mime="application/json",
        use_container_width=True,
    )
    with st.expander("Preview packet"):
        st.markdown(packet)

st.info("No ERP records were modified. ChangeGuard is decision support only; consequential actions require human approval.")
st.caption("Synthetic hackathon environment · NORTHSTAR-MFG · no production writes")
