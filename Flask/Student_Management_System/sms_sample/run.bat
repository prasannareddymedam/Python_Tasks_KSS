@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
start "API - keep open" cmd /k python server.py
start http://127.0.0.1:5001
python app.py
pause
