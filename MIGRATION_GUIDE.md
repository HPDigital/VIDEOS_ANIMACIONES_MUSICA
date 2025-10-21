# 📦 Guía de Migración

Esta guía explica las diferencias entre el código original monolítico (versión anterior) y el nuevo sistema refactorizado modular.

> **Nota**: El archivo monolítico `UNIVARIADOS_MUSICA.py` ha sido eliminado del proyecto. Esta guía se mantiene como referencia histórica para usuarios que migren de versiones anteriores.

## 🔄 Cambios Principales

### Arquitectura

**Antes (Monolítico):**
```
UNIVARIADOS_MUSICA.py (926 líneas)
└── Clase IndicadorAnimaciones
    ├── Todo el procesamiento
    ├── Todas las animaciones
    └── Todo el procesamiento de video
```

**Ahora (Modular):**
```
Sistema Modular
├── config.py           - Configuración centralizada
├── data_processor.py   - Procesamiento de datos
├── animation_renderer.py - Generación de animaciones
├── video_processor.py  - Procesamiento de video/audio
├── gui.py             - Interfaz gráfica
└── main.py            - Punto de entrada
```

## 🆕 Nuevas Características

### 1. Interfaz Gráfica

**Antes:**
- Solo modo código
- Modificar código para cambiar parámetros

**Ahora:**
- GUI completa con tkinter
- Configuración visual de todos los parámetros
- Log en tiempo real
- Selección visual de tipos de animación

### 2. Configuración con .env

**Antes:**
```python
CARPETA_DATOS = r"C:\Users\HP\Desktop\DATOS POSTS LINKEDIN\DATOS ECONOMICOS"
FRASE_BUSCADA = "Investigadores..."
```

**Ahora:**
```env
# .env
DATOS_DIR=DATOS ECONOMICOS
FRASE_BUSCADA=Investigadores...
```

### 3. Modo CLI

**Antes:**
```python
# Modificar main y ejecutar
indicador.run_all()
```

**Ahora:**
```bash
# Línea de comandos con argumentos
python main.py --cli --types bar barh --audio "music.mp3"
```

### 4. Separación de Responsabilidades

**Antes:**
```python
class IndicadorAnimaciones:
    # Todo mezclado: datos, animación, video
    def construir_df_final(self): ...
    def render_bar_race(self): ...
    def _add_bgm_to_video(self): ...
```

**Ahora:**
```python
# Cada módulo tiene una responsabilidad
class DataProcessor:
    def construir_df_final(self): ...

class AnimationRenderer:
    def render_bar_race(self): ...

class VideoProcessor:
    def add_bgm_to_video(self): ...
```

## 🔧 Cómo Migrar tu Código Existente

### Si usabas el código directamente:

**Antes (código monolítico - ya no disponible):**
```python
# Este código ya no funciona en la versión actual
# from UNIVARIADOS_MUSICA import IndicadorAnimaciones
#
# indicador = IndicadorAnimaciones(
#     carpeta_datos=CARPETA_DATOS,
#     frase_buscada=FRASE_BUSCADA,
#     n_bars=14,
#     audio_path=r"C:\...\musica.mp3",
#     # ... muchos más parámetros
# )
# indicador.run_all()
```

**Ahora - Opción 1 (GUI):**
```bash
python main.py
# Configurar en la interfaz
```

**Ahora - Opción 2 (CLI):**
```bash
python main.py --cli \
  --frase "Tu indicador" \
  --audio "MUSICA/musica.mp3" \
  --all
```

**Ahora - Opción 3 (Programático):**
```python
from config import Config
from data_processor import DataProcessor
from animation_renderer import AnimationRenderer
from video_processor import VideoProcessor

# 1. Procesar datos
processor = DataProcessor(
    carpeta_datos=Config.DATOS_DIR,
    frase_buscada="Tu indicador"
)
df = processor.construir_df_final()
df_prep = DataProcessor.prepara_datos(df)

# 2. Configurar video
video_proc = VideoProcessor(
    bgm_mode="loop",
    bgm_volume=0.3
)

# 3. Crear renderer
renderer = AnimationRenderer(
    df=df_prep,
    frase_buscada="Tu indicador",
    videos_dir=Config.VIDEOS_DIR,
    video_processor=video_proc,
    audio_path="MUSICA/musica.mp3"
)

# 4. Generar
renderer.render_bar_vertical_race()
renderer.render_barh_race()
# ...
```

## 📝 Tabla de Equivalencias

### Métodos de la Clase Original → Nuevo Sistema

| Original | Nuevo Sistema |
|----------|---------------|
| `IndicadorAnimaciones.__init__()` | `DataProcessor()` + `AnimationRenderer()` + `VideoProcessor()` |
| `construir_df_final()` | `DataProcessor.construir_df_final()` |
| `_prepara()` | `DataProcessor.prepara_datos()` |
| `render_hist_race()` | `AnimationRenderer.render_hist_race()` |
| `render_bar_vertical_race()` | `AnimationRenderer.render_bar_vertical_race()` |
| `render_barh_race()` | `AnimationRenderer.render_barh_race()` |
| `render_line_race()` | `AnimationRenderer.render_line_race()` |
| `render_kde_race()` | `AnimationRenderer.render_kde_race()` |
| `render_area_race()` | `AnimationRenderer.render_area_race()` |
| `render_step_race()` | `AnimationRenderer.render_step_race()` |
| `render_rug_race()` | `AnimationRenderer.render_rug_race()` |
| `render_ecdf_race()` | `AnimationRenderer.render_ecdf_race()` |
| `_add_bgm_to_video()` | `VideoProcessor.add_bgm_to_video()` |
| `cleanup()` | `AnimationRenderer.cleanup()` |
| `run_all()` | `main.py --cli --all` |

### Parámetros

| Original | Nuevo (.env o CLI) |
|----------|-------------------|
| `carpeta_datos` | `DATOS_DIR` / `--datos-dir` |
| `frase_buscada` | `FRASE_BUSCADA` / `--frase` |
| `n_bars` | `N_BARS` / `--n-bars` |
| `autor` | `AUTOR` / `--autor` |
| `fuente` | `FUENTE` / `--fuente` |
| `audio_path` | `AUDIO_DEFAULT` / `--audio` |
| `bgm_mode` | `BGM_MODE` / `--bgm-mode` |
| `bgm_volume` | `BGM_VOLUME` / `--bgm-volume` |
| `pasos_por_periodo` | `PASOS_POR_PERIODO` / `--pasos` |
| `duracion_periodo_ms` | `DURACION_PERIODO_MS` / `--duracion` |
| `dpi` | `DPI` / `--dpi` |
| `top_k_series` | `TOP_K_SERIES` / `--top-k` |
| `bins_hist` | `BINS_HIST` / `--bins` |

## 🎯 Ventajas del Nuevo Sistema

### 1. Mantenibilidad
- Código más limpio y organizado
- Fácil de encontrar y modificar funcionalidades
- Mejor separación de responsabilidades

### 2. Extensibilidad
- Agregar nuevos tipos de animación es más simple
- Fácil añadir nuevos procesadores de datos
- Modular para diferentes fuentes de datos

### 3. Usabilidad
- GUI para usuarios no técnicos
- CLI para automatización
- API programática para integración

### 4. Configuración
- Archivo .env para configuración sin tocar código
- Valores por defecto sensatos
- Fácil cambiar entre proyectos

### 5. Testing
- Módulos independientes fáciles de testear
- Mejor manejo de errores
- Logs más informativos

## 🚀 Migrando Scripts Existentes

Si tenías scripts que usaban el código original:

**Script Original (obsoleto):**
```python
# mi_script.py
# Este código ya no funciona - solo como referencia
# from UNIVARIADOS_MUSICA import IndicadorAnimaciones
#
# def generar_para_pib():
#     ind = IndicadorAnimaciones(
#         carpeta_datos=r"C:\datos",
#         frase_buscada="PIB per capita",
#         audio_path=r"C:\music.mp3"
#     )
#     ind.run_all()
#
# if __name__ == "__main__":
#     generar_para_pib()
```

**Script Nuevo:**
```python
# mi_script.py
import subprocess

def generar_para_pib():
    subprocess.run([
        "python", "main.py", "--cli",
        "--frase", "PIB per capita",
        "--audio", "MUSICA/music.mp3",
        "--all"
    ])

if __name__ == "__main__":
    generar_para_pib()
```

O usando la API programática:

```python
# mi_script.py
from pathlib import Path
from config import Config
from data_processor import DataProcessor
from animation_renderer import AnimationRenderer
from video_processor import VideoProcessor

def generar_para_pib():
    # Configurar
    Config.FRASE_BUSCADA = "PIB per capita"
    
    # Procesar
    processor = DataProcessor(Config.DATOS_DIR, Config.FRASE_BUSCADA)
    df = processor.construir_df_final()
    df_prep = DataProcessor.prepara_datos(df)
    
    # Renderizar
    video_proc = VideoProcessor()
    renderer = AnimationRenderer(
        df=df_prep,
        frase_buscada=Config.FRASE_BUSCADA,
        videos_dir=Config.VIDEOS_DIR,
        video_processor=video_proc,
        audio_path=str(Config.MUSICA_DIR / "music.mp3")
    )
    
    # Generar todas
    renderer.render_bar_vertical_race()
    renderer.render_barh_race()
    renderer.render_line_race()
    
    AnimationRenderer.cleanup()

if __name__ == "__main__":
    generar_para_pib()
```

## 📋 Checklist de Migración

- [ ] Instalar dependencias: `pip install -r requirements.txt`
- [ ] Crear archivo `.env` desde `.env.example`
- [ ] Ajustar ruta de FFmpeg en `.env`
- [ ] Verificar estructura de carpetas (DATOS ECONOMICOS, MUSICA, VIDEOS)
- [ ] Probar con GUI: `python main.py`
- [ ] Probar con CLI: `python main.py --cli --types bar`
- [ ] Migrar scripts personalizados si los tienes
- [ ] Actualizar documentación interna si aplica

## 🔄 Estado del Proyecto

El sistema actual es completamente modular y no incluye el código monolítico original. Si tienes una versión anterior con `UNIVARIADOS_MUSICA.py`, deberás migrar completamente al nuevo sistema.

**Ventajas del Sistema Actual:**
- ✅ Interfaz gráfica intuitiva
- ✅ Mejor organización del código
- ✅ Más fácil de mantener y extender
- ✅ Trabajo en equipo facilitado
- ✅ Automatización vía CLI
- ✅ Configuración centralizada

## 🆘 Problemas Comunes en la Migración

### Rutas Absolutas
**Problema:** El código original usaba rutas absolutas hardcodeadas.

**Solución:** Usa rutas relativas o configura en `.env`:
```env
DATOS_DIR=DATOS ECONOMICOS  # Relativa al proyecto
```

### Configuración Dispersa
**Problema:** Configuración estaba en múltiples lugares del código.

**Solución:** Todo centralizado en `.env` y `config.py`.

### Llamadas Directas
**Problema:** El código original se llamaba directamente.

**Solución:** Usa `main.py` como punto de entrada único.

## 📚 Recursos Adicionales

- [README.md](README.md) - Documentación completa
- [QUICKSTART.md](QUICKSTART.md) - Inicio rápido
- Código comentado en cada módulo

---

Si tienes problemas con la migración, revisa los ejemplos en `main.py` o abre un issue en el repositorio.


