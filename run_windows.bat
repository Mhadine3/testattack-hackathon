@echo off
cd /d "%~dp0"
title TestAttack

where ollama >nul 2>nul || if not exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
  echo Installing Ollama...
  winget install -e --id Ollama.Ollama --accept-source-agreements --accept-package-agreements
)
set "PATH=%PATH%;%LOCALAPPDATA%\Programs\Ollama"
where ollama >nul 2>nul || (echo Ollama is missing. Install it from https://ollama.com then run this file again. & pause & exit /b 1)
curl -s http://localhost:11434 >nul 2>nul || (start "" /min ollama serve & timeout /t 8 /nobreak >nul)

set "PY="
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "PY=python"
if not defined PY if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY (echo Python 3.10 or newer is missing. & pause & exit /b 1)

echo.
echo === Pilot ===
"%PY%" pipeline\run_pipeline.py --pilot || (echo The pilot failed. Read the message above. & pause & exit /b 1)
echo.
echo === Full quick test ===
"%PY%" pipeline\run_pipeline.py --out data\my_run || (echo The test stopped. Run this file again to resume. & pause & exit /b 1)
echo.
echo Finished. Results are in data\my_run
pause
