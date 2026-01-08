@echo off
echo Starting TryMe Development Environment...
echo.

echo Starting Backend API Server...
cd backend
start "Backend API" cmd /k "python main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting Frontend Development Server...
cd ../frontend
start "Frontend" cmd /k "npm run dev"

echo.
echo TryMe Development Environment Started!
echo.
echo Frontend: http://localhost:3000
echo Backend API: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit...
pause > nul
