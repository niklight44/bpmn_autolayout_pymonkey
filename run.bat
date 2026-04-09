@echo off
setlocal

if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate.bat
pip install -r requirements.txt
call npm install
call npm run build:bundle
python debug_env.py
python main.py
