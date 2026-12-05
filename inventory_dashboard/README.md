# ChangeGuard MFG | Inventory Reconciliation

A read-only portfolio add-on to [ChangeGuard MFG](https://github.com/Esoham/ChangeGuard_MFG_SUBMIT_READY_FLAT-). The original answers whether an engineering change is ready for release. This add-on answers a different question: **What on the shelf disagrees with the ERP, and where should the next shift look first?** It can run without the original repo, a database server, an LLM, or an API key.

![Dashboard showing the synthetic Northstar case](docs/dashboard.png)

## Run locally

Use Python 3.11 or later. From the root of the ChangeGuard repository:

```bash
cd inventory_dashboard
python -m venv .venv
```

Activate the environment: Windows PowerShell: `.\.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`. On Windows where PowerShell activation is disabled, use `.venv\Scripts\python.exe` in place of `python` below.

```bash
python -m pip install -r requirements.txt
python -m streamlit run dashboard.py --server.address 127.0.0.1
```

This add-on does not modify the existing UI, seed database, or benchmark. The Northstar example uses the original fictional tenant and EC‑1012 part/revision identifiers; the simulated physical count records are new.

## Security and data boundaries

The public portfolio shows a screenshot and case study, not a hosted upload service. The Streamlit app defaults to loopback only and keeps its cross-origin and request-forgery protections on. Run it from `inventory_dashboard/` so Streamlit loads this project’s configuration. Do not bind it to a public interface or disable those protections. Use fictional or authorized CSVs only, and never commit real ERP exports, credentials, or Streamlit secrets. The app does not call an AI service or write back to the ERP.

Dependency version updates are proposed by Dependabot for review. Run the test suite before merging updates.

## 60-second walkthrough

1. Open **Northstar demo**. The synthetic ERP and count files produce 13 stock keys, 11 comparable counts, 7 exact matches, 17 confirmed units short, and 8 rows requiring review.
2. Filter **Location → MRB** and **Status → Shortage**. The EC‑1012 part `P-1200`, revision A, shows ERP **18** and physical **15**, a **−3** variance. Revision B matches separately in `LINE-1`. Combining revisions would hide which material needs review.
3. Go back to **All locations** and choose **Count missing**. `P-611` has no count, so its variance is blank. Compare that with `P-310`, an actual zero count and a confirmed 10-unit shortage.
4. Download the filtered exception queue and read the shift handoff. Recount and check transactions before making an ERP adjustment. The tool never changes ERP data.

## How it works

- **Python** validates CSV structure, nonnegative integer quantities, and unique part/revision/bin keys before loading. It rejects duplicate keys instead of guessing how to aggregate them. Keys are stripped and normalized to uppercase.
- **DuckDB SQL** matches the two sources with a full outer join, retaining unmatched rows on both sides. The status order keeps missing or unlisted counts distinct from a confirmed variance; the below-minimum flag is independent of variance.
- **Streamlit** provides filters, metrics, a downloadable exception list, and a deterministic handoff. The displayed exact count ratio only includes keys with both values. Units short are summed without cancelling them against overages.

### CSV contract

| Source | Columns |
| --- | --- |
| ERP | `part_number,revision,location,qty_on_hand,min_qty` |
| Physical count | `part_number,revision,location,counted_qty` |

Both files must represent the same snapshot and quantity unit. Use one row per stock key, UTF‑8, and no formulas in identifiers. Aggregate any legitimate lot-level counts before loading, unless the input schema is deliberately extended to include lots. Maximum: 2 MB and 20,000 rows per input. Missing values in output are blank, never assumed to be zero. Local CSV processing uses an in-memory database. Use only synthetic or authorized data.

### Verify

From `inventory_dashboard/`:

```bash
python -m unittest discover -s tests -v
```

Tested with Python 3.12, DuckDB 2.0.1, and Streamlit 1.68.0. Synthetic demo outcomes are not production performance metrics. The demo does not connect to a real ERP or use AI to set quantities.

### Portfolio talking point

“I built a read-only SQL dashboard that reconciles ERP inventory against physical cycle counts at the part, revision, and bin level. I tested the failure cases: missing counts don’t turn into false shortages, duplicate keys are rejected, and revisions can’t get mixed together.”
