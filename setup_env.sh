#!/bin/bash
# Script de instalación rápida para Linux/macOS

echo "================================================"
echo "Generador de Animaciones Económicas"
echo "Script de Instalación Automática"
echo "================================================"
echo ""

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 no está instalado"
    echo "Por favor, instale Python 3.9 o superior"
    exit 1
fi

echo "[1/4] Python detectado"
python3 --version

# Crear entorno virtual
echo ""
echo "[2/4] Creando entorno virtual..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "[ERROR] No se pudo crear el entorno virtual"
    exit 1
fi

# Activar entorno virtual
echo ""
echo "[3/4] Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo ""
echo "[4/4] Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] No se pudieron instalar las dependencias"
    exit 1
fi

# Crear .env si no existe
if [ ! -f .env ]; then
    echo ""
    echo "Creando archivo .env desde .env.example..."
    cp .env.example .env
    echo "[OK] Archivo .env creado. Por favor, edítelo para ajustar la ruta de FFmpeg."
fi

echo ""
echo "================================================"
echo "Instalación completada exitosamente!"
echo "================================================"
echo ""
echo "Para ejecutar el programa:"
echo "  1. Activa el entorno: source venv/bin/activate"
echo "  2. Ejecuta la GUI: python main.py"
echo "  3. O ejecuta CLI: python main.py --cli"
echo ""
echo "No olvide instalar FFmpeg:"
echo "  - macOS: brew install ffmpeg"
echo "  - Ubuntu/Debian: sudo apt-get install ffmpeg"
echo ""
echo "Y ajustar su ruta en .env"
echo ""


