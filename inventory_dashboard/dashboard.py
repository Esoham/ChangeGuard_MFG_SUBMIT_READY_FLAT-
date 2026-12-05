"""Streamlit entry point: python -m streamlit run dashboard.py."""
import pandas as pd
import streamlit as st

from reconcile import ACTIONS, ROOT, InputError, metrics, reconcile, to_csv

st.set_page_config(page_title="Inventory Reconciliation | ChangeGuard", layout="wide")
st.markdown("""
<style>
.block-container {max-width:1180px; padding-top:2.3rem; padding-bottom:3rem;}
.cg-hero {background:#12343B;color:#FFF;border-radius:16px;padding:1.45rem 1.7rem;margin-bottom:1.25rem;}
.cg-kicker {color:#A4E1D5;letter-spacing:.12em;font-size:.75rem;font-weight:700;}
.cg-hero h1 {font-size:clamp(1.45rem,5vw,2.55rem);padding:.14rem 0;color:#FFF;}
.cg-hero p {margin:0;font-size:1rem;color:#E3F2F2;}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums;}
</style>
<div class="cg-hero"><div class="cg-kicker">CHANGEGUARD MFG · OPERATIONS PORTFOLIO</div>
<h1>Inventory reconciliation</h1>
<p>Compare an ERP snapshot to physical counts and see what to investigate first.</p></div>
""", unsafe_allow_html=True)

mode = st.radio("Data source", ["Northstar demo", "Upload two CSVs"], horizontal=True)
if mode == "Northstar demo":
    erp = (ROOT / "demo_data/erp.csv").read_bytes()
    counts = (ROOT / "demo_data/counts.csv").read_bytes()
    st.caption("Fictional Northstar MFG data. EC‑1012 stock is shown as two separate revisions.")
else:
    st.caption("Read-only, same snapshot period and units. Use fictional or authorized data only.")
    with st.expander("CSV format and sample files"):
        st.code("ERP: part_number,revision,location,qty_on_hand,min_qty\nCounts: part_number,revision,location,counted_qty", language="text")
        st.download_button("Download sample ERP export", (ROOT / "demo_data/erp.csv").read_bytes(), "erp.csv", "text/csv")
        st.download_button("Download sample counts", (ROOT / "demo_data/counts.csv").read_bytes(), "counts.csv", "text/csv")
    left, right = st.columns(2)
    first = left.file_uploader("ERP snapshot CSV", type="csv")
    second = right.file_uploader("Physical count CSV", type="csv")
    if first is None or second is None:
        st.info("Upload both files to reconcile them.")
        st.stop()
    erp, counts = first.getvalue(), second.getvalue()

try:
    rows = reconcile(erp, counts)
except InputError as exc:
    st.error(str(exc))
    st.stop()

stats = metrics(rows)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Stock keys", stats["locations"], help="One part, revision, and location combination.")
m2.metric("Exact count matches", f"{stats['exact_matches']} / {stats['compared']}", help="Only rows with quantities from both sources. Exact rows can still be below minimum.")
m3.metric("Units short", stats["units_short"], help="Confirmed shortages only. Never offsets with overages or treats missing counts as zero.")
m4.metric("Rows to review", stats["review_rows"])

st.subheader("Exception queue")
locations = sorted({r["location"] for r in rows})
col1, col2 = st.columns(2)
location = col1.selectbox("Location", ["All locations", *locations])
status = col2.selectbox("Status", ["Needs review", "All statuses", *ACTIONS])
shown = [
    r for r in rows
    if (location == "All locations" or r["location"] == location)
    and (status == "All statuses" or (status == "Needs review" and r["status"] != "Matched") or r["status"] == status)
]
st.caption(f"{len(shown)} of {len(rows)} rows · Variance = counted quantity minus ERP quantity.")
if not shown:
    st.info("No rows match these filters.")
else:
    frame = pd.DataFrame(shown)
    numbers = ["erp_qty", "counted_qty", "min_qty", "variance"]
    frame[numbers] = frame[numbers].astype("Int64")
    st.dataframe(
        frame, hide_index=True, width="stretch",
        column_order=["status", "part_number", "revision", "location", "erp_qty", "counted_qty", "variance", "min_qty", "below_minimum", "next_step"],
        column_config={
            "status": "Status", "part_number": "Part", "revision": "Rev", "location": "Bin",
            "erp_qty": st.column_config.NumberColumn("ERP", format="%d"),
            "counted_qty": st.column_config.NumberColumn("Count", format="%d"),
            "variance": st.column_config.NumberColumn("Variance", format="%d"),
            "min_qty": st.column_config.NumberColumn("Minimum", format="%d"),
            "below_minimum": "Below min", "next_step": "Suggested next step",
        },
    )
    st.download_button("Download these rows (CSV)", to_csv(shown), "inventory-reconciliation.csv", "text/csv")

st.subheader("Shift handoff")
missing = sum(r["status"] == "Count missing" for r in rows)
unlisted = sum(r["status"] == "Unlisted stock" for r in rows)
below = sum(r["below_minimum"] is True for r in rows)
st.info(
    f"Full snapshot: {stats['review_rows']} rows to review and {stats['units_short']} confirmed units short. "
    f"{missing} missing count(s) and {unlisted} unlisted stock row(s) need verification. "
    f"{below} counted row(s) are below the ERP minimum, including any shortage rows under minimum."
)
st.caption("Review and approve adjustments outside this tool. This dashboard never changes inventory records.")
