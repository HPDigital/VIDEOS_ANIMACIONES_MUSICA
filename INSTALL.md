# 📦 Instrucciones de Instalación Detalladas

Guía paso a paso para instalar y configurar el Generador de Animaciones Económicas.

## 📋 Requisitos del Sistema

### Software Requerido

| Software | Versión Mínima | Descarga |
|----------|---------------|----------|
| Python | 3.9+ | [python.org](https://www.python.org/downloads/) |
| FFmpeg | 4.0+ | [ffmpeg.org](https://ffmpeg.org/download.html) |
| Git | 2.0+ (opcional) | [git-scm.com](https://git-scm.com/downloads) |

### Espacio en Disco
- **Instalación**: ~200 MB
- **Por video generado**: 5-50 MB (depende de duración y DPI)
- **Recomendado**: 1 GB libre

### Memoria RAM
- **Mínimo**: 4 GB
- **Recomendado**: 8 GB o más

## 🪟 Instalación en Windows

### Método 1: Instalación Automática (Recomendado)

1. **Descargar FFmpeg**
   - Ve a [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
   - Descarga "Windows builds" (ffmpeg-release-full.7z)
   - Extrae a `C:\FFmpeg\`
   - Verifica que existe: `C:\FFmpeg\bin\ffmpeg.exe`

2. **Ejecutar instalador automático**
   ```cmd
   setup_env.bat
   ```
   
   Este script:
   - Verifica Python
   - Crea entorno virtual
   - Instala dependencias
   - Crea archivo `.env`

3. **Verificar instalación**
   ```cmd
   venv\Scripts\activate
   python --version
   python -c "import matplotlib; print('OK')"
   ```

4. **Iniciar aplicación**
   ```cmd
   python main.py
   ```

### Método 2: Instalación Manual

1. **Instalar Python**
   - Descarga desde [python.org](https://www.python.org/downloads/)
   - Durante instalación: ✅ "Add Python to PATH"
   - Verifica: `python --version`

2. **Instalar FFmpeg**
   - Descarga y extrae a `C:\FFmpeg\`
   - Agrega a PATH (opcional):
     - Sistema → Variables de entorno
     - PATH → Nuevo → `C:\FFmpeg\bin`
   - Verifica: `ffmpeg -version`

3. **Crear entorno virtual**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```

4. **Instalar dependencias**
   ```cmd
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Configurar .env**
   ```cmd
   copy .env.example .env
   notepad .env
   ```
   
   Edita y ajusta:
   ```env
   FFMPEG_PATH=C:\FFmpeg\bin\ffmpeg.exe
   ```

6. **Probar instalación**
   ```cmd
   python main.py
   ```

## 🐧 Instalación en Linux

### Ubuntu/Debian

1. **Instalar dependencias del sistema**
   ```bash
   sudo apt-get update
   sudo apt-get install -y python3 python3-pip python3-venv ffmpeg
   ```

2. **Verificar instalaciones**
   ```bash
   python3 --version  # Debe ser 3.9+
   ffmpeg -version
   ```

3. **Clonar o descargar proyecto**
   ```bash
   cd VIDEOS_ANIMACIONES_MUSICA
   ```

4. **Ejecutar instalador automático**
   ```bash
   chmod +x setup_env.sh
   ./setup_env.sh
   ```

5. **Activar e iniciar**
   ```bash
   source venv/bin/activate
   python main.py
   ```

### Fedora/RHEL/CentOS

1. **Instalar dependencias**
   ```bash
   sudo dnf install python3 python3-pip python3-virtualenv ffmpeg
   ```

2. **Continuar desde paso 3 de Ubuntu/Debian**

### Arch Linux

1. **Instalar dependencias**
   ```bash
   sudo pacman -S python python-pip ffmpeg
   ```

2. **Continuar desde paso 3 de Ubuntu/Debian**

## 🍎 Instalación en macOS

### Método 1: Con Homebrew (Recomendado)

1. **Instalar Homebrew** (si no está instalado)
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Instalar Python y FFmpeg**
   ```bash
   brew install python ffmpeg
   ```

3. **Verificar instalaciones**
   ```bash
   python3 --version
   ffmpeg -version
   ```

4. **Ejecutar instalador automático**
   ```bash
   cd VIDEOS_ANIMACIONES_MUSICA
   chmod +x setup_env.sh
   ./setup_env.sh
   ```

5. **Activar e iniciar**
   ```bash
   source venv/bin/activate
   python main.py
   ```

### Método 2: Manual

1. **Instalar Python**
   - Descarga desde [python.org](https://www.python.org/downloads/)
   - Instala normalmente

2. **Instalar FFmpeg**
   - Descarga desde [ffmpeg.org](https://ffmpeg.org/download.html)
   - Sigue instrucciones de instalación para macOS

3. **Continuar con pasos de Linux**

## 🔧 Configuración Post-Instalación

### 1. Archivo .env

Edita `.env` con tus preferencias:

```env
# Rutas (relativas al proyecto)
DATOS_DIR=DATOS ECONOMICOS
MUSICA_DIR=MUSICA
VIDEOS_DIR=VIDEOS

# FFmpeg (ajustar según tu sistema)
FFMPEG_PATH=C:\FFmpeg\bin\ffmpeg.exe     # Windows
# FFMPEG_PATH=/usr/bin/ffmpeg            # Linux
# FFMPEG_PATH=/opt/homebrew/bin/ffmpeg   # macOS M1/M2

# Personalización
AUTOR=Tu Nombre
FUENTE=Tu Fuente de Datos

# Parámetros (ajustar según necesidad)
N_BARS=14
DPI=144
DURACION_PERIODO_MS=1500
```

### 2. Estructura de Carpetas

Asegúrate de tener:

```
VIDEOS_ANIMACIONES_MUSICA/
├── DATOS ECONOMICOS/    ← Archivos Excel aquí
├── MUSICA/              ← Archivos MP3/WAV aquí
└── VIDEOS/              ← Se crea automáticamente
```

### 3. Verificar FFmpeg

```bash
# Desde el entorno virtual activado
python -c "from config import Config; print('FFmpeg OK' if Config.validate_ffmpeg() else 'FFmpeg NO encontrado')"
```

## ✅ Verificación de Instalación

### Test Completo

1. **Activar entorno**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

2. **Verificar módulos**
   ```bash
   python -c "import pandas, numpy, matplotlib, seaborn, moviepy; print('✅ Todos los módulos OK')"
   ```

3. **Verificar configuración**
   ```bash
   python -c "from config import Config; print(Config.to_dict())"
   ```

4. **Iniciar GUI**
   ```bash
   python main.py
   ```
   
   Debe abrir una ventana con 3 pestañas.

5. **Test CLI**
   ```bash
   python main.py --help
   ```
   
   Debe mostrar todas las opciones disponibles.

## 🐛 Solución de Problemas de Instalación

### Error: "python no se reconoce"

**Windows:**
- Reinstala Python marcando "Add to PATH"
- O agrega manualmente: `C:\Python3X\` y `C:\Python3X\Scripts\`

**Linux/macOS:**
- Usa `python3` en lugar de `python`

### Error: "No module named 'pandas'"

```bash
# Asegúrate de estar en el entorno virtual
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

# Reinstala dependencias
pip install -r requirements.txt
```

### Error: "FFmpeg no encontrado"

1. **Verifica instalación:**
   ```bash
   # Windows
   C:\FFmpeg\bin\ffmpeg.exe -version
   
   # Linux/macOS
   ffmpeg -version
   ```

2. **Si no está instalado:**
   - Windows: Descarga y extrae a `C:\FFmpeg\`
   - Linux: `sudo apt-get install ffmpeg`
   - macOS: `brew install ffmpeg`

3. **Actualiza .env:**
   ```env
   FFMPEG_PATH=/ruta/correcta/a/ffmpeg
   ```

### Error: "Permission denied" (Linux/macOS)

```bash
chmod +x setup_env.sh
chmod +x main.py
```

### Error: "No se puede crear entorno virtual"

```bash
# Instala venv
# Ubuntu/Debian
sudo apt-get install python3-venv

# O usa virtualenv
pip install virtualenv
virtualenv venv
```

### Error en instalación de MoviePy

```bash
# Instala dependencias de sistema
# Ubuntu/Debian
sudo apt-get install python3-dev

# Fedora
sudo dnf install python3-devel

# Luego reinstala
pip install --upgrade moviepy
```

## 🔄 Actualización

Para actualizar a una nueva versión:

```bash
# Activar entorno
source venv/bin/activate  # o venv\Scripts\activate en Windows

# Actualizar dependencias
pip install --upgrade -r requirements.txt

# Verificar cambios en .env.example
diff .env.example .env

# Aplicar cambios necesarios a tu .env
```

## 🗑️ Desinstalación

Para desinstalar completamente:

```bash
# 1. Desactivar entorno virtual
deactivate

# 2. Eliminar entorno virtual
# Windows
rmdir /s venv

# Linux/macOS
rm -rf venv

# 3. (Opcional) Eliminar videos generados
# Windows
rmdir /s VIDEOS

# Linux/macOS
rm -rf VIDEOS

# 4. (Opcional) Desinstalar FFmpeg según tu sistema
```

## 📚 Próximos Pasos

Después de una instalación exitosa:

1. Lee el [QUICKSTART.md](QUICKSTART.md) para generar tu primera animación
2. Explora la [README.md](README.md) para opciones avanzadas
3. Revisa [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md) si vienes del código anterior

## 🆘 Soporte

Si encuentras problemas:

1. Revisa esta guía completa
2. Verifica que cumples los requisitos del sistema
3. Consulta la sección de solución de problemas
4. Revisa el log en la pestaña Log de la GUI
5. Abre un issue en el repositorio con:
   - Sistema operativo y versión
   - Versión de Python
   - Mensaje de error completo
   - Pasos para reproducir el problema

---

¡Instalación completa! Ahora estás listo para generar animaciones impresionantes. 🚀


