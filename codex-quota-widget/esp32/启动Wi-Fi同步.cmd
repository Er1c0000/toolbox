@echo off
setlocal
set "PYTHONUTF8=1"
"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" "%~dp0wifi_bridge.py" --ble-fallback %*
