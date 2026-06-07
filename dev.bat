@echo off
chcp 65001 >nul
setlocal EnableExtensions

rem NordReview — локальный запуск API + Web
cd /d "%~dp0"

echo.
echo  NordReview — dev (API + Web)
echo  ============================
echo.

if not exist "apps\api\static\demo\sample.pdf" (
  echo [setup] Demo PDF...
  python scripts\generate_demo_pdf.py
  if errorlevel 1 (
    echo ERROR: не удалось создать demo PDF. Проверьте Python.
    pause
    exit /b 1
  )
)

if not exist "node_modules\" (
  echo [setup] npm install...
  call npm install
  if errorlevel 1 (
    echo ERROR: npm install failed.
    pause
    exit /b 1
  )
)

echo [setup] Python API dependencies...
pip install -e "apps\api[dev]" -q
if errorlevel 1 (
  echo ERROR: pip install failed. Проверьте Python и интернет.
  pause
  exit /b 1
)

echo [setup] Освобождаем порты 8000 и 5173...
call "%~dp0scripts\free-dev-ports.bat"
timeout /t 1 /nobreak >nul

echo.
echo [start] API  http://localhost:8000
start "NordReview API" cmd /k "cd /d ""%~dp0apps\api"" && python -m uvicorn nordreview_api.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 2 /nobreak >nul

echo [start] Web  http://localhost:5173
start "NordReview Web" cmd /k "cd /d ""%~dp0"" && npm run dev -w @nordreview/web"

echo.
echo  API health : http://localhost:8000/api/health
echo  Web        : http://localhost:5173  (только этот порт!)
echo  Не открывайте 5174/5175 — это старые процессы. Запустите stop-dev.bat
echo  Demo       : http://localhost:5173/p/demo
echo  QR admin   : http://localhost:5173/admin/qr
echo  Log panel  : http://localhost:5173/log
echo  API log    : apps\api\logs\nordreview.log
echo  Phone WiFi  : NORDREVIEW_PUBLIC_WEB_URL=http://YOUR_LAN_IP:5173 in .env
echo  Remote QR   : remote-tunnel.bat  then set HTTPS URL in .env and restart
echo.
echo  Остановка: закройте окна "NordReview API" и "NordReview Web".
echo.
pause
