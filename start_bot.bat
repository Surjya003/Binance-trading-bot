@echo off
echo Starting Binance Trading Bot...

echo Installing/Updating dependencies...
pip install -r requirements.txt

echo Starting API server...
start cmd /k "python launch_bot.py"

echo.
echo API server started. Opening frontend in browser...
timeout /t 3 /nobreak >nul

echo Opening frontend...
start frontend/index.html

echo.
echo Bot is now running!
echo API: http://localhost:5000
echo Frontend: frontend/index.html
pause