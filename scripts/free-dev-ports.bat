@echo off
rem Внутренний скрипт: освободить порты без pause (вызывается из dev.bat)
setlocal EnableExtensions

for %%P in (8000 5173 5174 5175 5176) do (
  for /f "tokens=5" %%A in ('netstat -ano ^| findstr /R /C:":%%P .*LISTENING" 2^>nul') do (
    echo [stop] PID %%A port %%P
    taskkill /F /PID %%A >nul 2>&1
  )
)

endlocal
