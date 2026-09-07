# ChangeGuard MFG — Windows Quick Start

## Fastest path
1. Extract this archive into a folder such as `ChangeGuard_MFG_SUBMIT_READY`.
2. Open that folder in VS Code.
3. Double-click `RUN_CHANGEGUARD.bat` in File Explorer, or run it from the VS Code terminal.
4. The script creates `.venv`, installs dependencies, seeds the synthetic database, checks EC-1012, and launches the Streamlit UI.

## Manual commands
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python demo_data\seed_database.py
python -m app.cli EC-1012
python -m streamlit run app\ui\streamlit_app.py
```

## Submission verification
After setup:
```powershell
python scripts\verify_submission.py
```
Or double-click `VERIFY_SUBMISSION.bat`.

The project is intentionally decision-support only. It has no production write tools.
