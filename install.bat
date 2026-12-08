@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Instale Python 3.11 ou 3.12 pelo python.org.
  pause
  exit /b 1
)
py -3 -m venv .venv || goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
.venv\Scripts\python.exe -m playwright install chromium || goto error
echo Instalacao concluida. Abra start.bat.
pause
exit /b 0
:error
echo Falha na instalacao. Veja o erro acima.
pause
exit /b 1
