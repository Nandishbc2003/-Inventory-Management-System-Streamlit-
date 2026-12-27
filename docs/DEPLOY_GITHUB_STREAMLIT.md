
# 📦 Inventory Management System - Streamlit Full Stack

Grand colorful animated UI (HTML/CSS/JS inside Streamlit) + Python + SQLite Database + Python API layer.

## Run Local
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Upload to GitHub
1. Create new GitHub repository: `inventory-management-system`
2. Upload all files from this zip (keep folder structure)
3. Commit

## Deploy on Streamlit Cloud
1. Go to https://share.streamlit.io
2. New app → select your GitHub repo
3. Branch: `main`
4. Main file path: `app.py`
5. Deploy

## Files
- `app.py` - Streamlit UI screens
- `database.py` - SQLite DB, tables, seed demo data
- `api.py` - Python API functions + optional FastAPI
- `ui.py` - HTML/CSS animated grand UI
- `docs/FEATURES_50.md` - 50 features Why/Input/Logic/Screen/Filter/Excel/Test
- `sample_data/products_sample.csv` - import sample

## Note on Database
SQLite works for demo/small use. Streamlit Cloud storage is temporary, use Backup button in Settings. For permanent production, connect PostgreSQL/Supabase/MySQL in database.py.

## Optional HTTP API
```bash
pip install fastapi uvicorn
uvicorn api:fastapi_app --reload
# http://127.0.0.1:8000/docs
```
