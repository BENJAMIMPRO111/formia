@echo off
cd /d "%~dp0"
py -3.12 --version >nul 2>nul
if errorlevel 1 (
 py -3.11 --version >nul 2>nul
 if errorlevel 1 goto python_missing
 py -3.11 -m venv .venv || goto error
) else (
 py -3.12 -m venv .venv || goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
.venv\Scripts\python.exe -m playwright install chromium || goto error
echo Instalacao concluida. Abra start.bat para ver o guia interno.
pause
exit /b 0
:python_missing
echo Python 3.12 ou 3.11 e necessario para executar o Formia.
echo Baixe em https://www.python.org/downloads/ e instale o launcher py.
pause
exit /b 1
:error
echo Falha na instalacao. Veja o erro acima.
pause
exit /b 1
