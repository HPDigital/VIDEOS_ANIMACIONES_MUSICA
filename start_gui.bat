@echo off
REM Script de inicio rápido para la GUI

echo ================================================
echo Generador de Animaciones Economicas
echo ================================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv\Scripts\activate.bat" (
    echo [!] Entorno virtual no encontrado
    echo.
    echo Ejecutando instalacion automatica...
    call setup_env.bat
    if errorlevel 1 (
        echo [ERROR] La instalacion fallo
        pause
        exit /b 1
    )
)

REM Activar entorno virtual
echo [*] Activando entorno virtual...
call venv\Scripts\activate.bat

REM Verificar FFmpeg
echo [*] Verificando FFmpeg...
python -c "from config import Config; exit(0 if Config.validate_ffmpeg() else 1)" 2>nul
if errorlevel 1 (
    echo.
    echo [!] ADVERTENCIA: FFmpeg no encontrado en la ruta configurada
    echo     Ruta actual: ver archivo .env
    echo     Descarga FFmpeg de: https://ffmpeg.org/download.html
    echo     Y ajusta FFMPEG_PATH en el archivo .env
    echo.
    echo [*] Continuando de todos modos...
    timeout /t 3 >nul
)

REM Iniciar GUI
echo [*] Iniciando interfaz grafica...
echo.
python main.py

pause


