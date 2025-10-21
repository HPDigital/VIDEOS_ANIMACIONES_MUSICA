@echo off
REM Script de inicio rápido para CLI

echo ================================================
echo Generador de Animaciones Economicas - CLI
echo ================================================
echo.

REM Verificar si existe el entorno virtual
if not exist "venv\Scripts\activate.bat" (
    echo [!] Entorno virtual no encontrado
    echo.
    echo Por favor, ejecute primero: setup_env.bat
    pause
    exit /b 1
)

REM Activar entorno virtual
call venv\Scripts\activate.bat

REM Verificar argumentos
if "%1"=="" (
    echo Uso: start_cli.bat [opciones]
    echo.
    echo Ejemplos:
    echo   start_cli.bat                    - Generar con opciones por defecto
    echo   start_cli.bat --all              - Generar todas las animaciones
    echo   start_cli.bat --types bar barh   - Solo barras verticales y horizontales
    echo.
    echo Para ver todas las opciones:
    echo   start_cli.bat --help
    echo.
    pause
    exit /b 0
)

REM Ejecutar con argumentos
python main.py --cli %*

pause


