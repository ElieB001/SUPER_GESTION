@echo off
cd /d %~dp0
start "" /B python -m streamlit run app.py
exit
