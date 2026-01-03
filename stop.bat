@echo off
echo ============================================
echo Supply Chain AI Platform - Stop Services
echo ============================================
echo.

echo Stopping Docker services...
docker-compose down

echo.
echo All services stopped.
pause
