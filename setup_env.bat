@echo off
REM Script de instalación rápida para Windows

echo ================================================
echo Generador de Animaciones Economicas
echo Script de Instalacion Automatica
echo ================================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no esta instalado o no esta en PATH
    echo Por favor, instale Python 3.9 o superior desde python.org
    pause
    exit /b 1
)

echo [1/4] Python detectado
python --version

REM Crear entorno virtual
echo.
echo [2/4] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno virtual
    pause
    exit /b 1
)

REM Activar entorno virtual
echo.
echo [3/4] Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo.
echo [4/4] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] No se pudieron instalar las dependencias
    pause
    exit /b 1
)

REM Crear .env si no existe
if not exist .env (
    echo.
    echo Creando archivo .env desde .env.example...
    copy .env.example .env >nul
    echo [OK] Archivo .env creado. Por favor, editelo para ajustar la ruta de FFmpeg.
)

echo.
echo ================================================
echo Instalacion completada exitosamente!
echo ================================================
echo.
echo Para ejecutar el programa:
echo   1. Activa el entorno: venv\Scripts\activate
echo   2. Ejecuta la GUI: python main.py
echo   3. O ejecuta CLI: python main.py --cli
echo.
echo No olvide instalar FFmpeg y ajustar su ruta en .env
echo.
pause


