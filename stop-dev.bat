@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"

echo.
echo  NordReview — остановка dev-серверов (порты 8000, 5173)
echo  =======================================================
echo.

for %%P in (8000 5173 5174 5175 5176) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING" 2^>nul') do (
    echo Завершение PID %%A на порту %%P...
    taskkill /F /PID %%A >nul 2>&1
  )
)

echo.
echo  Готово. Теперь запустите dev.bat
echo.
pause
