@echo off
chcp 65001 >nul
title ESPACIO BAMBU - Rutinas automaticas
echo.
echo  ============================================
echo    ESPACIO BAMBU - Centro de Educacion del Movimiento
echo    Rutinas automaticas para alumnos
echo  ============================================
echo.

cd /d "%~dp0"

where py >nul 2>&1
if errorlevel 1 (
  echo  [ERROR] No se encontro Python.
  echo  Instala Python desde https://www.python.org/downloads/
  echo  IMPORTANTE: marca la casilla "Add Python to PATH".
  pause
  exit /b 1
)

py -c "import flask" >nul 2>&1
if errorlevel 1 (
  echo  Instalando Flask (solo la primera vez)...
  py -m pip install flask
)

echo  Abriendo el navegador en http://localhost:5001
echo  Presiona Ctrl+C para detener.
echo.
start "" http://localhost:5001
py app.py
pause
