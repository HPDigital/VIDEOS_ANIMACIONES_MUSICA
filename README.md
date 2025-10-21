# 🎬 Generador de Animaciones Económicas

Sistema profesional para generar animaciones de datos económicos con música de fondo.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 📋 Características

- ✅ **Múltiples tipos de gráficas animadas**: Histogramas, barras, líneas, KDE, área, escalera, rug plots, ECDF
- 🎵 **Música de fondo automática**: Añade música sincronizada a tus videos
- 🖥️ **Interfaz gráfica moderna**: GUI intuitiva con tkinter
- 💻 **Modo línea de comandos**: Para automatización y scripts
- ⚙️ **Altamente configurable**: Personaliza todos los aspectos de las animaciones
- 📊 **Procesamiento inteligente**: Detecta automáticamente indicadores en archivos Excel

## 🚀 Instalación

### Requisitos Previos

1. **Python 3.9 o superior**
2. **FFmpeg** (necesario para generar videos)
   - Windows: Descargar de [ffmpeg.org](https://ffmpeg.org/download.html)
   - macOS: `brew install ffmpeg`
   - Linux: `sudo apt-get install ffmpeg`

### Pasos de Instalación

1. **Clonar o descargar el proyecto**

```bash
cd VIDEOS_ANIMACIONES_MUSICA
```

2. **Crear un entorno virtual (recomendado)**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

3. **Instalar dependencias**

```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**

Copia el archivo `.env.example` como `.env` y ajusta los valores:

```bash
# Windows
copy .env.example .env

# Linux/macOS
cp .env.example .env
```

Edita `.env` y ajusta especialmente la ruta de FFmpeg:

```env
FFMPEG_PATH=C:\FFmpeg\bin\ffmpeg.exe  # Windows
# o
FFMPEG_PATH=/usr/bin/ffmpeg  # Linux/macOS
```

## 📖 Uso

### Modo GUI (Interfaz Gráfica)

La forma más sencilla de usar el programa:

```bash
python main.py
```

o simplemente:

```bash
python gui.py
```

**Interfaz incluye:**
- ⚙️ Pestaña de **Configuración**: Ajusta todos los parámetros
- 🎬 Pestaña de **Generación**: Selecciona tipos de animación y ejecuta
- 📋 Pestaña de **Log**: Monitorea el progreso en tiempo real

### Modo CLI (Línea de Comandos)

Para automatización o uso avanzado:

```bash
# Generar animaciones por defecto (barras verticales, horizontales y líneas)
python main.py --cli

# Generar solo histograma y KDE
python main.py --cli --types hist kde

# Generar todas las animaciones
python main.py --cli --all

# Especificar archivo de música
python main.py --cli --audio "MUSICA/mi_cancion.mp3" --audio-credit "Music by Artist"

# Personalizar parámetros
python main.py --cli --n-bars 10 --dpi 180 --duracion 2000

# Ver todas las opciones
python main.py --help
```

### Estructura de Archivos

```
VIDEOS_ANIMACIONES_MUSICA/
│
├── DATOS ECONOMICOS/       # Archivos Excel con datos (uno por país)
│   ├── ALEMANIA.xls
│   ├── BRASIL.xls
│   ├── CHINA.xls
│   └── ...
│
├── MUSICA/                 # Archivos de audio para música de fondo
│   ├── cancion1.mp3
│   ├── cancion2.mp3
│   └── ...
│
├── VIDEOS/                 # Videos generados (se crea automáticamente)
│
├── config.py               # Módulo de configuración
├── data_processor.py       # Procesamiento de datos
├── animation_renderer.py   # Generación de animaciones
├── video_processor.py      # Procesamiento de video/audio
├── gui.py                  # Interfaz gráfica
├── main.py                 # Punto de entrada principal
│
├── .env                    # Configuración local (crear desde .env.example)
├── .env.example            # Plantilla de configuración
├── requirements.txt        # Dependencias
└── README.md              # Este archivo
```

## 🎨 Tipos de Animaciones

El sistema genera 9 tipos diferentes de animaciones:

1. **Histograma** (`hist`): Distribución de valores por año
2. **Barras Verticales** (`bar`): Comparación entre países con barras verticales
3. **Barras Horizontales** (`barh`): Racing bar chart horizontal
4. **Líneas** (`line`): Evolución temporal de múltiples series
5. **KDE** (`kde`): Estimación de densidad kernel
6. **Área** (`area`): Gráfico de área para series temporales
7. **Escalera** (`step`): Gráfico de escalera
8. **Rug Plot** (`rug`): Distribución de puntos
9. **ECDF** (`ecdf`): Función de distribución acumulada empírica

## ⚙️ Configuración

### Variables de Entorno (`.env`)

| Variable | Descripción | Valor por defecto |
|----------|-------------|-------------------|
| `DATOS_DIR` | Carpeta con archivos Excel | `DATOS ECONOMICOS` |
| `MUSICA_DIR` | Carpeta con archivos de audio | `MUSICA` |
| `VIDEOS_DIR` | Carpeta de salida | `VIDEOS` |
| `FFMPEG_PATH` | Ruta a FFmpeg | `C:\FFmpeg\bin\ffmpeg.exe` |
| `AUTOR` | Nombre del autor | `Herwig Poleyn` |
| `FUENTE` | Fuente de datos | `Eurostat` |
| `N_BARS` | Número de barras a mostrar | `14` |
| `PASOS_POR_PERIODO` | Interpolación entre años | `20` |
| `DURACION_PERIODO_MS` | Duración de cada año (ms) | `1500` |
| `DPI` | Resolución del video | `144` |
| `BGM_MODE` | Modo de música (`loop`/`cut`) | `loop` |
| `BGM_VOLUME` | Volumen de la música (0-1) | `0.30` |

### Formato de Archivos Excel

Los archivos Excel deben tener:
- Una columna llamada "Indicator Name" (o similar)
- Columnas con años (últimas 25 columnas se usan)
- Una fila por indicador
- Valores numéricos

Ejemplo:

| Indicator Name | ... | 2020 | 2021 | 2022 | 2023 |
|---------------|-----|------|------|------|------|
| PIB per capita | ... | 35000 | 36000 | 37000 | 38000 |

## 🎵 Música de Fondo

El sistema puede añadir música de fondo automáticamente:

1. Coloca archivos MP3/WAV en la carpeta `MUSICA/`
2. En la GUI, selecciona el archivo de audio
3. Configura el modo:
   - **Loop**: La música se repite hasta el final del video
   - **Cut**: La música se corta a la duración del video

La música incluye fade-in, fade-out y ajuste de volumen automático.

## 🛠️ Solución de Problemas

### Error: "FFmpeg no encontrado"

**Solución**: Instala FFmpeg y ajusta `FFMPEG_PATH` en `.env`

### Error: "No se encontraron archivos Excel"

**Solución**: Verifica que `DATOS_DIR` apunte a la carpeta correcta con archivos `.xls` o `.xlsx`

### Error: "No se encontró el indicador"

**Solución**: Revisa que la frase de búsqueda coincida con los nombres en tus archivos Excel

### Videos sin sonido

**Solución**: 
- Verifica que el archivo de audio existe
- Verifica que FFmpeg tiene soporte para AAC (codec de audio)
- Intenta con un archivo MP3 simple

### La interfaz no responde

**Solución**: El procesamiento se hace en un thread separado, pero puede tomar tiempo. Revisa el log para ver el progreso.

## 📊 Ejemplos

### Ejemplo 1: PIB per capita

```bash
python main.py --cli \
  --frase "PIB per capita" \
  --types bar barh line \
  --audio "MUSICA/economic_theme.mp3" \
  --autor "Tu Nombre" \
  --fuente "World Bank"
```

### Ejemplo 2: Todas las animaciones con configuración personalizada

```bash
python main.py --cli \
  --all \
  --n-bars 10 \
  --dpi 200 \
  --duracion 2000 \
  --pasos 30
```

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👤 Autor

**Herwig Poleyn**

- Email: tu_email@ejemplo.com
- LinkedIn: [Tu Perfil](https://linkedin.com/in/tu-perfil)

## 🙏 Agradecimientos

- **Matplotlib** y **Seaborn** por las capacidades de visualización
- **MoviePy** por el procesamiento de video
- **Pandas** por el manejo de datos
- **FFmpeg** por la codificación de video

## 📸 Screenshots

### Interfaz Principal
![GUI Screenshot](docs/screenshot_gui.png)

### Ejemplo de Animación
![Animation Example](docs/example_animation.gif)

---

**Nota**: Este README asume que tienes los datos en el formato especificado. Ajusta las rutas y configuraciones según tu caso de uso específico.

Para más información o soporte, abre un issue en el repositorio del proyecto.


