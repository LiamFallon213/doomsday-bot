@echo off
rem Sets the bot up the first time, checks everything, then runs it and starts it again if it crashes.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -3 -m venv .venv
if not exist .venv\Scripts\python.exe (
  echo Python wasn't found. Install it from python.org, then run this again.
  pause
  exit /b 1
)
.venv\Scripts\python -m pip install -q -r requirements.txt
if errorlevel 1 (
  pause
  exit /b 1
)
if not exist .env (
  copy .env.example .env >nul
  echo Made .env. Paste your bot token after DISCORD_TOKEN=, save it, and run this again.
  notepad .env
  exit /b 1
)
.venv\Scripts\python -m doomsday_bot --check
if errorlevel 1 (
  pause
  exit /b 1
)
:start
.venv\Scripts\python -m doomsday_bot
echo The bot stopped. Starting it again in 15 seconds. Close this window to quit.
timeout /t 15 >nul
goto start
