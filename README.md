# Waste Management Prototype

This prototype implements a minimal Flask app for training, reporting, simple shop and facility listing using a local JSON file as database.

Quick start:

1. Create a virtualenv and activate it.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

2. Open http://127.0.0.1:5000

Notes:
- Data is stored in `data.json` in repository root.
- Uploaded photos are saved to `uploads/`.
