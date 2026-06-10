@echo off
cd /d %~dp0
echo === DeepSeek Monitor ===
echo.

echo [1] Starting balance fetcher (30s interval)...
start /min python fetch_balance.py

echo [2] Starting monitor widget...
python widget_test.py

pause
