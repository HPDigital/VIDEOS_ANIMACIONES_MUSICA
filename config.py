"""
Módulo de configuración para el proyecto de Animaciones Económicas.
Maneja la carga de variables de entorno y configuraciones por defecto.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


class Config:
    """
    Clase de configuración que centraliza todas las variables del proyecto.
    """
    
    # Directorio base del proyecto
    BASE_DIR = Path(__file__).parent.resolve()
    
    # Directorios de datos
    DATOS_DIR = BASE_DIR / os.getenv('DATOS_DIR', 'DATOS ECONOMICOS')
    MUSICA_DIR = BASE_DIR / os.getenv('MUSICA_DIR', 'MUSICA')
    VIDEOS_DIR = BASE_DIR / os.getenv('VIDEOS_DIR', 'VIDEOS')
    
    # FFmpeg
    FFMPEG_PATH = os.getenv('FFMPEG_PATH', r'C:\FFmpeg\bin\ffmpeg.exe')
    
    # Autor y fuente
    AUTOR = os.getenv('AUTOR', 'Herwig Poleyn')
    FUENTE = os.getenv('FUENTE', 'Eurostat')
    
    # Configuración de animación
    N_BARS = int(os.getenv('N_BARS', '14'))
    PASOS_POR_PERIODO = int(os.getenv('PASOS_POR_PERIODO', '20'))
    DURACION_PERIODO_MS = int(os.getenv('DURACION_PERIODO_MS', '1500'))
    DPI = int(os.getenv('DPI', '144'))
    TOP_K_SERIES = int(os.getenv('TOP_K_SERIES', '14'))
    BINS_HIST = int(os.getenv('BINS_HIST', '12'))
    
    # Configuración de música
    BGM_MODE = os.getenv('BGM_MODE', 'loop')
    BGM_VOLUME = float(os.getenv('BGM_VOLUME', '0.30'))
    BGM_START = float(os.getenv('BGM_START', '0.0'))
    BGM_FADEIN = float(os.getenv('BGM_FADEIN', '0.8'))
    BGM_FADEOUT = float(os.getenv('BGM_FADEOUT', '0.8'))
    BGM_SUFFIX = os.getenv('BGM_SUFFIX', '_bgm')
    BGM_OVERWRITE = os.getenv('BGM_OVERWRITE', 'False').lower() == 'true'
    
    # Valores por defecto
    FRASE_BUSCADA = os.getenv('FRASE_BUSCADA', 
                              'Investigadores dedicados a investigación y desarrollo (por cada millón de personas)')
    AUDIO_DEFAULT = os.getenv('AUDIO_DEFAULT', 'Music by Maksym Malko from Pixabay.mp3')
    
    @classmethod
    def ensure_directories(cls):
        """Crea los directorios necesarios si no existen."""
        cls.VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_audio_path(cls, audio_file: Optional[str] = None) -> Optional[Path]:
        """
        Obtiene la ruta completa de un archivo de audio.
        
        Args:
            audio_file: Nombre del archivo de audio (opcional).
        
        Returns:
            Path completo al archivo o None.
        """
        if not audio_file:
            audio_file = cls.AUDIO_DEFAULT
        
        if audio_file:
            audio_path = cls.MUSICA_DIR / audio_file
            if audio_path.exists():
                return audio_path
        return None
    
    @classmethod
    def get_available_audio_files(cls) -> list[str]:
        """
        Obtiene la lista de archivos de audio disponibles.
        
        Returns:
            Lista de nombres de archivos de audio.
        """
        if not cls.MUSICA_DIR.exists():
            return []
        
        audio_files = []
        for ext in ['.mp3', '.wav', '.ogg', '.flac']:
            audio_files.extend([f.name for f in cls.MUSICA_DIR.glob(f'*{ext}')])
        
        return sorted(audio_files)
    
    @classmethod
    def validate_ffmpeg(cls) -> bool:
        """
        Valida que FFmpeg esté disponible.
        
        Returns:
            True si FFmpeg está disponible, False en caso contrario.
        """
        ffmpeg_path = Path(cls.FFMPEG_PATH)
        return ffmpeg_path.exists() and ffmpeg_path.is_file()
    
    @classmethod
    def to_dict(cls) -> dict:
        """
        Convierte la configuración a un diccionario.
        
        Returns:
            Diccionario con todas las configuraciones.
        """
        return {
            'DATOS_DIR': str(cls.DATOS_DIR),
            'MUSICA_DIR': str(cls.MUSICA_DIR),
            'VIDEOS_DIR': str(cls.VIDEOS_DIR),
            'FFMPEG_PATH': cls.FFMPEG_PATH,
            'AUTOR': cls.AUTOR,
            'FUENTE': cls.FUENTE,
            'N_BARS': cls.N_BARS,
            'PASOS_POR_PERIODO': cls.PASOS_POR_PERIODO,
            'DURACION_PERIODO_MS': cls.DURACION_PERIODO_MS,
            'DPI': cls.DPI,
            'TOP_K_SERIES': cls.TOP_K_SERIES,
            'BINS_HIST': cls.BINS_HIST,
            'BGM_MODE': cls.BGM_MODE,
            'BGM_VOLUME': cls.BGM_VOLUME,
            'BGM_START': cls.BGM_START,
            'BGM_FADEIN': cls.BGM_FADEIN,
            'BGM_FADEOUT': cls.BGM_FADEOUT,
            'BGM_SUFFIX': cls.BGM_SUFFIX,
            'BGM_OVERWRITE': cls.BGM_OVERWRITE,
            'FRASE_BUSCADA': cls.FRASE_BUSCADA,
            'AUDIO_DEFAULT': cls.AUDIO_DEFAULT,
        }


# Inicializar configuración al importar
Config.ensure_directories()




if __name__ == "__main__":
    pass
