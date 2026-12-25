@echo off
rem Makes the PS Vita data from your own copy of the PC game.
rem Drop the game's folder (the one with Ntraholic.exe) on this file.
setlocal
set "GAME=%~f1"
cd /d "%~dp0"
set "PY=py -3"
%PY% --version >nul 2>&1 || set "PY=python"
%PY% --version >nul 2>&1 || (
  echo Python 3 was not found. Please install it from https://www.python.org/downloads/ and start this file again.
  pause
  exit /b 1
)
if not defined GAME set /p "GAME=Drop the game's folder into this window and press Enter: "
set "GAME=%GAME:"=%"
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv || goto failed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt || goto failed
".venv\Scripts\python.exe" convert.py "%GAME%" ntraholic || goto failed
echo.
echo Now copy the folder "ntraholic" to ux0:data/ on the Vita, for example with VitaShell over USB.
pause
exit /b 0
:failed
echo.
echo Something went wrong. The lines above say what.
pause
exit /b 1
