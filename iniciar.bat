@echo off
chcp 65001 >nul
title Consultorio - Sandra Cruz
cd /d "%~dp0"

set PY=py -3
%PY% --version >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1 || (
  echo No encuentro Python. Instalalo desde https://www.python.org/downloads/
  echo y marca la casilla "Add python.exe to PATH" durante la instalacion.
  pause
  exit /b 1
)

if not exist "venv\Scripts\python.exe" (
  echo Preparando el sistema por primera vez, esto puede tardar un par de minutos...
  %PY% -m venv venv || (pause & exit /b 1)
  venv\Scripts\python -m pip install --upgrade pip >nul
  venv\Scripts\python -m pip install -r requirements.txt || (pause & exit /b 1)
)

echo Deja esta ventana abierta mientras usas el sistema. Cerrarla apaga el sistema.
venv\Scripts\python app.py
pause
