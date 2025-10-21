# 🚀 Guía Rápida de Inicio

Esta guía te ayudará a generar tu primera animación en menos de 5 minutos.

## ⚡ Inicio Rápido

### Windows

1. **Instalar FFmpeg**
   - Descarga FFmpeg desde [ffmpeg.org](https://ffmpeg.org/download.html)
   - Extrae a `C:\FFmpeg\`
   - O ajusta la ruta en `.env`

2. **Ejecutar instalación automática**
   ```cmd
   setup_env.bat
   ```

3. **Activar entorno e iniciar GUI**
   ```cmd
   venv\Scripts\activate
   python main.py
   ```

### Linux/macOS

1. **Instalar FFmpeg**
   ```bash
   # macOS
   brew install ffmpeg
   
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   ```

2. **Ejecutar instalación automática**
   ```bash
   chmod +x setup_env.sh
   ./setup_env.sh
   ```

3. **Activar entorno e iniciar GUI**
   ```bash
   source venv/bin/activate
   python main.py
   ```

## 📝 Uso Básico

### Con Interfaz Gráfica (Recomendado)

1. **Ejecuta la GUI**
   ```bash
   python main.py
   ```

2. **En la pestaña "Configuración":**
   - Verifica la carpeta de datos (debe contener archivos Excel)
   - Escribe la frase del indicador a buscar
   - Selecciona archivo de música (opcional)
   - Ajusta autor y fuente

3. **En la pestaña "Generación":**
   - Selecciona los tipos de animación deseados
   - Click en "▶️ GENERAR ANIMACIONES"
   - Monitorea el progreso en la pestaña "Log"

4. **Resultado:**
   - Los videos se guardan en la carpeta `VIDEOS/`

### Desde Línea de Comandos

```bash
# Generar animación básica
python main.py --cli

# Generar tipos específicos
python main.py --cli --types bar barh line

# Con música
python main.py --cli --audio "MUSICA/mi_cancion.mp3"
```

## 🎯 Primer Proyecto de Ejemplo

### Datos de Ejemplo

Asegúrate de tener archivos Excel en `DATOS ECONOMICOS/` con este formato:

| Indicator Name | ... | 2020 | 2021 | 2022 | 2023 |
|---------------|-----|------|------|------|------|
| PIB per capita | ... | 35000 | 36000 | 37000 | 38000 |
| Desempleo (%) | ... | 5.5 | 5.2 | 4.8 | 4.5 |

### Generar tu Primera Animación

1. **Modo GUI:**
   - Abre `python main.py`
   - Frase: "PIB per capita"
   - Selecciona "Barras Horizontales" y "Líneas"
   - Click "Generar"

2. **Modo CLI:**
   ```bash
   python main.py --cli \
     --frase "PIB per capita" \
     --types barh line \
     --n-bars 10
   ```

3. **Verifica el resultado:**
   - Los videos están en `VIDEOS/`
   - Reproduce y revisa

## 🎨 Personalización Rápida

### Cambiar Colores y Estilo

Edita `config.py` o usa la GUI para ajustar:
- DPI (resolución)
- Número de barras
- Duración de cada período

### Añadir Música

1. Coloca archivos MP3 en `MUSICA/`
2. En la GUI, pestaña Configuración:
   - Marca "Añadir música de fondo"
   - Selecciona tu archivo
   - Elige modo Loop o Cut
   - Ajusta volumen (0.0 - 1.0)

### Ajustar Velocidad

En la GUI, pestaña Configuración:
- **Pasos por período**: Más pasos = animación más suave pero más lenta
- **Duración período (ms)**: Menos tiempo = animación más rápida

## 🔧 Solución de Problemas Comunes

### "FFmpeg no encontrado"
```bash
# Verifica instalación
ffmpeg -version

# Si no está instalado, instálalo
# Windows: Descarga de ffmpeg.org
# macOS: brew install ffmpeg
# Linux: sudo apt-get install ffmpeg
```

Luego edita `.env`:
```env
FFMPEG_PATH=/ruta/a/ffmpeg  # Linux/macOS
FFMPEG_PATH=C:\FFmpeg\bin\ffmpeg.exe  # Windows
```

### "No se encontraron archivos Excel"

Verifica que:
1. La carpeta `DATOS ECONOMICOS` existe
2. Contiene archivos `.xls` o `.xlsx`
3. La ruta en `.env` es correcta

### "No se encontró el indicador"

La frase debe coincidir con el texto en "Indicator Name":
- Usa palabras clave importantes
- No necesita ser exacta
- Ejemplo: "PIB" encontrará "PIB per capita", "PIB total", etc.

## 📊 Ejemplos de Fases de Búsqueda

| Frase | Encuentra |
|-------|-----------|
| "PIB per capita" | PIB per capita en dólares |
| "desempleo" | Tasa de desempleo, Desempleo juvenil |
| "investigadores" | Investigadores en I+D |
| "inflacion" | Inflación anual, IPC |

## 🎬 Tipos de Animaciones Recomendados

Para comenzar, usa estos tipos:

1. **Barras Horizontales** (`barh`): Ideal para comparaciones entre países
2. **Líneas** (`line`): Perfecto para tendencias temporales
3. **Barras Verticales** (`bar`): Bueno para panorama general

Más adelante experimenta con:
- **KDE**: Para distribuciones
- **Área**: Para acumulados
- **ECDF**: Para análisis estadístico

## 💡 Consejos Pro

1. **Genera primero sin música** para verificar que todo funciona
2. **Usa 10-15 fps y DPI 144** para balance entre calidad y tamaño
3. **Limita a 3-4 tipos** de animación por ejecución para ahorrar tiempo
4. **Revisa el log** si algo falla - contiene información detallada

## 📚 Siguiente Paso

- Lee el [README.md](README.md) completo para opciones avanzadas
- Explora el código para personalizaciones
- Experimenta con diferentes indicadores y configuraciones

## 🆘 Soporte

Si tienes problemas:
1. Revisa la pestaña Log en la GUI
2. Consulta [README.md](README.md) sección "Solución de Problemas"
3. Verifica que FFmpeg funciona: `ffmpeg -version`
4. Asegúrate que los Excel tienen el formato correcto

---

¡Listo! Ahora estás preparado para crear increíbles animaciones de datos económicos. 🎉


