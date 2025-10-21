"""
Punto de entrada principal para el generador de animaciones económicas.

Este módulo permite ejecutar el programa en modo GUI o CLI.
"""

import sys
import argparse
import matplotlib as mpl
import seaborn as sns

from pathlib import Path
from config import Config
from data_processor import DataProcessor
from animation_renderer import AnimationRenderer
from video_processor import VideoProcessor


def setup_matplotlib():
    """Configura Matplotlib y Seaborn."""
    mpl.rcParams['animation.ffmpeg_path'] = Config.FFMPEG_PATH
    mpl.rcParams['font.family'] = 'DejaVu Sans'
    sns.set_theme(style="whitegrid", context="talk")


def run_gui():
    """Ejecuta la interfaz gráfica."""
    from gui import main as gui_main
    gui_main()


def run_cli(args):
    """
    Ejecuta el programa en modo línea de comandos.
    
    Args:
        args: Argumentos de línea de comandos.
    """
    setup_matplotlib()
    
    print("=" * 70)
    print("Generador de Animaciones Económicas - Modo CLI")
    print("=" * 70)
    
    # Validar FFmpeg
    if not Config.validate_ffmpeg():
        print(f"ERROR: FFmpeg no encontrado en: {Config.FFMPEG_PATH}")
        print("Por favor, instale FFmpeg o ajuste la ruta en .env")
        sys.exit(1)
    
    # 1. Procesar datos
    print("\n📊 Procesando datos...")
    processor = DataProcessor(
        carpeta_datos=Path(args.datos_dir or Config.DATOS_DIR),
        frase_buscada=args.frase or Config.FRASE_BUSCADA
    )
    
    try:
        df_final = processor.construir_df_final()
        print(f"✅ Datos procesados: {df_final.shape[0]} años, {df_final.shape[1]} países")
    except Exception as e:
        print(f"❌ Error al procesar datos: {e}")
        sys.exit(1)
    
    # Preparar datos
    df_prepared = DataProcessor.prepara_datos(df_final)
    
    # 2. Configurar procesador de video
    video_processor = None
    audio_path = None
    
    if args.audio:
        audio_path = str(Path(args.audio))
        video_processor = VideoProcessor(
            bgm_mode=args.bgm_mode or Config.BGM_MODE,
            bgm_volume=args.bgm_volume if args.bgm_volume is not None else Config.BGM_VOLUME,
            bgm_start=Config.BGM_START,
            bgm_fadein=Config.BGM_FADEIN,
            bgm_fadeout=Config.BGM_FADEOUT,
            bgm_suffix=Config.BGM_SUFFIX,
            bgm_overwrite=Config.BGM_OVERWRITE
        )
    
    # 3. Crear renderizador
    renderer = AnimationRenderer(
        df=df_prepared,
        frase_buscada=args.frase or Config.FRASE_BUSCADA,
        videos_dir=Path(args.videos_dir or Config.VIDEOS_DIR),
        n_bars=args.n_bars or Config.N_BARS,
        autor=args.autor or Config.AUTOR,
        fuente=args.fuente or Config.FUENTE,
        audio_credit=args.audio_credit,
        pasos_por_periodo=args.pasos or Config.PASOS_POR_PERIODO,
        duracion_periodo_ms=args.duracion or Config.DURACION_PERIODO_MS,
        dpi=args.dpi or Config.DPI,
        top_k_series=args.top_k or Config.TOP_K_SERIES,
        bins_hist=args.bins or Config.BINS_HIST,
        video_processor=video_processor,
        audio_path=audio_path
    )
    
    # 4. Determinar qué animaciones generar
    if args.all:
        animation_types = ['hist', 'bar', 'barh', 'line', 'kde', 'area', 'step', 'rug', 'ecdf']
    else:
        animation_types = args.types or ['bar', 'barh', 'line']
    
    # 5. Generar animaciones
    render_methods = {
        'hist': ('Histograma', renderer.render_hist_race),
        'bar': ('Barras Verticales', renderer.render_bar_vertical_race),
        'barh': ('Barras Horizontales', renderer.render_barh_race),
        'line': ('Líneas', renderer.render_line_race),
        'kde': ('KDE', renderer.render_kde_race),
        'area': ('Área', renderer.render_area_race),
        'step': ('Escalera', renderer.render_step_race),
        'rug': ('Rug Plot', renderer.render_rug_race),
        'ecdf': ('ECDF', renderer.render_ecdf_race),
    }
    
    total = len(animation_types)
    for idx, anim_type in enumerate(animation_types, 1):
        if anim_type not in render_methods:
            print(f"⚠️ Tipo de animación desconocido: {anim_type}")
            continue
        
        name, method = render_methods[anim_type]
        print(f"\n🎬 Generando {name} ({idx}/{total})...")
        
        try:
            output = method()
            print(f"✅ {name} completado: {output}")
        except Exception as e:
            print(f"❌ Error en {name}: {e}")
    
    # 6. Limpiar
    AnimationRenderer.cleanup()
    
    print("\n" + "=" * 70)
    print("🎉 Proceso completado!")
    print(f"📁 Videos guardados en: {renderer.videos_dir}")
    print("=" * 70)


def main():
    """Función principal."""
    parser = argparse.ArgumentParser(
        description="Generador de Animaciones Económicas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:

  # Ejecutar GUI (por defecto)
  python main.py

  # Ejecutar en modo CLI con opciones por defecto
  python main.py --cli

  # Generar solo barras horizontales y verticales
  python main.py --cli --types bar barh

  # Generar todas las animaciones
  python main.py --cli --all

  # Especificar datos y música
  python main.py --cli --datos-dir "DATOS ECONOMICOS" --audio "MUSICA/song.mp3"
        """
    )
    
    parser.add_argument('--cli', action='store_true',
                       help='Ejecutar en modo línea de comandos (sin GUI)')
    
    # Argumentos de datos
    parser.add_argument('--datos-dir', dest='datos_dir',
                       help='Carpeta con archivos Excel de datos')
    parser.add_argument('--frase', help='Frase del indicador a buscar')
    
    # Argumentos de animación
    parser.add_argument('--types', nargs='+', choices=['hist', 'bar', 'barh', 'line', 
                                                       'kde', 'area', 'step', 'rug', 'ecdf'],
                       help='Tipos de animación a generar')
    parser.add_argument('--all', action='store_true',
                       help='Generar todos los tipos de animación')
    
    # Argumentos de audio
    parser.add_argument('--audio', help='Ruta al archivo de audio')
    parser.add_argument('--audio-credit', help='Crédito del audio')
    parser.add_argument('--bgm-mode', choices=['loop', 'cut'],
                       help='Modo de música de fondo')
    parser.add_argument('--bgm-volume', type=float,
                       help='Volumen de la música (0-1)')
    
    # Argumentos de configuración
    parser.add_argument('--autor', help='Nombre del autor')
    parser.add_argument('--fuente', help='Fuente de los datos')
    parser.add_argument('--videos-dir', help='Directorio de salida para videos')
    
    # Argumentos de parámetros
    parser.add_argument('--n-bars', type=int, help='Número de barras')
    parser.add_argument('--pasos', type=int, help='Pasos por período')
    parser.add_argument('--duracion', type=int, help='Duración por período (ms)')
    parser.add_argument('--dpi', type=int, help='DPI de los videos')
    parser.add_argument('--top-k', type=int, help='Top K series para líneas')
    parser.add_argument('--bins', type=int, help='Bins para histogramas')
    
    args = parser.parse_args()
    
    if args.cli:
        run_cli(args)
    else:
        run_gui()


if __name__ == "__main__":
    main()


