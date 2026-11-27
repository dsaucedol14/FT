@echo off
chcp 65001 >nul
title Consultorio - acceso por internet
cd /d "%~dp0"
REM Publica el sistema con un tunel rapido de Cloudflare (la direccion cambia en cada arranque).
REM Cerrar esta ventana corta el acceso desde internet.

set CF=cloudflared
if exist "%~dp0cloudflared.exe" set CF="%~dp0cloudflared.exe"
%CF% --version >nul 2>&1 || (
  echo No encuentro cloudflared. Instalalo con:  winget install --id Cloudflare.cloudflared
  echo o descarga cloudflared-windows-amd64.exe, renombralo a cloudflared.exe y ponlo en esta carpeta.
  pause
  exit /b 1
)

curl -s -o nul http://127.0.0.1:5050/login || (
  if not exist "venv\Scripts\python.exe" (
    echo Primero abre el sistema una vez con iniciar.bat
    pause
    exit /b 1
  )
  start "Consultorio (servidor)" /min cmd /c "set FT_NO_BROWSER=1&& venv\Scripts\python app.py"
  timeout /t 4 >nul
)

echo Abriendo el tunel... espera la linea con https://....trycloudflare.com
echo (deja esta ventana abierta)
%CF% tunnel --no-autoupdate --url http://127.0.0.1:5050 2>&1 | findstr /i "trycloudflare.com"
pause
