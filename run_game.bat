@echo off
REM Double-click to start AI Game Master. Close this window to stop the game.
cd /d "%~dp0"
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
) else if exist "..\..\venv\Scripts\activate.bat" (
    call "..\..\venv\Scripts\activate.bat"
)
echo Starting AI Game Master... the browser will open by itself.
python app.py
pause
