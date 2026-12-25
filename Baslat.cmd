@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set "PIP_CACHE_DIR=%CD%\.cache"
set "UV_CACHE_DIR=%CD%\.cache\uv"
if not exist "panel\Scripts\python.exe" (
    echo Python 3.11 kontrol ediliyor...
    py -3.11 -m venv panel
    if errorlevel 1 (
        py -V:Astral/CPython3.11.15 -m venv panel
        if errorlevel 1 goto :python
    )
)
if not exist "panel\Scripts\uv.exe" (
    echo Arayuz kuruluyor. Ilk acilista internet gereklidir.
    panel\Scripts\python.exe -m pip install PySide6-Essentials==6.8.3 uv==0.11.19
    if errorlevel 1 goto :error
)
panel\Scripts\python.exe atolye.py
if errorlevel 1 goto :error
exit /b 0
:python
echo Python 3.11 x64 ve Python Launcher kurun. https://www.python.org/downloads/release/python-3119/
:error
pause
exit /b 1
