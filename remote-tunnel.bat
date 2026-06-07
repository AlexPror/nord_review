@echo off
chcp 65001 >nul
setlocal EnableExtensions

rem NordReview — публичный URL для QR (начальник / поле вне Wi‑Fi)
rem Сначала запустите dev.bat в другом окне!

cd /d "%~dp0"

echo.
echo  NordReview — удалённый доступ (туннель на порт 5173)
echo  =====================================================
echo.
echo  1. dev.bat уже должен работать (API + Web)
echo  2. Скопируйте HTTPS-URL из вывода ниже
echo  3. В .env задайте:
echo       NORDREVIEW_PUBLIC_WEB_URL=https://ВАШ-URL
echo     и добавьте тот же URL в NORDREVIEW_CORS_ORIGINS
echo  4. stop-dev.bat ^> dev.bat
echo  5. /admin/qr — проверьте URL, отправьте QR заново
echo.
echo  ПК и это окно должны быть включены, пока начальник смотрит.
echo.

where cloudflared >nul 2>&1
if not errorlevel 1 (
  echo [tunnel] Cloudflare Quick Tunnel...
  cloudflared tunnel --url http://localhost:5173
  goto :done
)

where ngrok >nul 2>&1
if not errorlevel 1 (
  echo [tunnel] ngrok...
  ngrok http 5173
  goto :done
)

echo [error] Не найден cloudflared и ngrok.
echo.
echo  Установите один из вариантов:
echo    winget install Cloudflare.cloudflared
echo    winget install ngrok.ngrok
echo.
echo  ngrok: один раз выполните  ngrok config add-authtoken ВАШ_ТОКЕН
echo  ^(токен на https://dashboard.ngrok.com/get-started/your-authtoken^)
echo.
pause
exit /b 1

:done
pause
