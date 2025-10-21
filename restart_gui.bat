@echo off
REM Script para reiniciar la GUI

echo ================================================
echo Reiniciando Interfaz Grafica
echo ================================================
echo.

REM Matar proceso Python si está corriendo
taskkill /F /IM python.exe /T 2>nul

REM Esperar un momento
timeout /t 2 /nobreak >nul

REM Activar entorno y ejecutar
call venv\Scripts\activate.bat
python main.py

pause


