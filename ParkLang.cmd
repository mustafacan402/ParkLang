@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Python ortami bulunamadi. README.md dosyasindaki kurulum adimlarini uygulayin.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m parklang
if errorlevel 1 (
    pause
    exit /b 1
)
