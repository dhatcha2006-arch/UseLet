# USELET Backend (Flask + SQLite)

Peer-to-peer rental marketplace REST API. *"Use what you need. Earn from what you own."*

## Setup
```powershell
cd USELET-BACKEND
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed_categories.py
python seed_admin.py
python run.py
```

## Run Tests
```powershell
pytest -v
```
