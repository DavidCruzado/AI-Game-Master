@echo off
REM Double-click to start AI Game Master. Close this window to stop the game.
cd /d "%~dp0"
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
) else if exist "..\..\venv\Scripts\activate.bat" (
    call "..\..\venv\Scripts\activate.bat"
)
REM Start the local Ollama backup model if it is not already running
tasklist /FI "IMAGENAME eq ollama.exe" | find /I "ollama.exe" >nul || (echo Starting Ollama backup... & start "" /min ollama serve)
echo Starting AI Game Master... the browser will open by itself.
python app.py
pause
