"""
Módulo de procesamiento de video y audio.
Maneja la adición de música de fondo a los videos generados.
"""

from pathlib import Path
from typing import Optional

# Detectar versión de MoviePy
try:
    from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip
    from moviepy.audio.fx import (
        AudioLoop, AudioFadeIn, AudioFadeOut, 
        MultiplyVolume, AudioDelay
    )
    MOVIEPY_NEW_API = True
except Exception:
    from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
    import moviepy.audio.fx.all as afx
    MOVIEPY_NEW_API = False


class VideoProcessor:
    """
    Procesa videos para añadir música de fondo.
    """
    
    def __init__(
        self,
        bgm_mode: str = "cut",
        bgm_volume: float = 0.30,
        bgm_start: float = 0.0,
        bgm_fadein: float = 0.8,
        bgm_fadeout: float = 0.8,
        bgm_suffix: str = "_bgm",
        bgm_overwrite: bool = False
    ):
        """
        Inicializa el procesador de video.
        
        Args:
            bgm_mode: Modo de música ("cut" o "loop").
            bgm_volume: Volumen relativo (0-1).
            bgm_start: Retraso de inicio en segundos.
            bgm_fadein: Fade-in en segundos.
            bgm_fadeout: Fade-out en segundos.
            bgm_suffix: Sufijo para archivos con música.
            bgm_overwrite: Si True, sobrescribe el archivo original.
        """
        self.bgm_mode = bgm_mode.lower()
        self.bgm_volume = float(bgm_volume)
        self.bgm_start = float(bgm_start)
        self.bgm_fadein = float(bgm_fadein)
        self.bgm_fadeout = float(bgm_fadeout)
        self.bgm_suffix = bgm_suffix
        self.bgm_overwrite = bool(bgm_overwrite)
    
    @staticmethod
    def _apply_effects_new(clip, effects):
        """
        Aplica efectos estilo MoviePy 2.x.
        
        Args:
            clip: Clip de audio.
            effects: Lista de efectos a aplicar.
        
        Returns:
            Clip con efectos aplicados.
        """
        if hasattr(clip, "with_effects"):
            return clip.with_effects(effects)
        for eff in effects:
            clip = eff(clip)
        return clip
    
    def add_bgm_to_video(
        self, 
        video_path: str, 
        audio_path: Optional[str] = None
    ) -> str:
        """
        Añade música de fondo a un video.
        
        Args:
            video_path: Ruta al video sin música.
            audio_path: Ruta al archivo de audio (opcional).
        
        Returns:
            Ruta al video con música.
        """
        if not audio_path:
            return video_path
        
        src = Path(video_path)
        if not src.exists():
            print(f"[BGM] No se encontró el video: {src}")
            return video_path
        
        out_path = src if self.bgm_overwrite else src.with_name(
            f"{src.stem}{self.bgm_suffix}{src.suffix}"
        )
        
        try:
            video = VideoFileClip(str(src))
            dur = float(video.duration or 0.0)
            
            if dur <= 0:
                video.close()
                print(f"[BGM] Duración inválida del video: {src}")
                return video_path
            
            audio_raw = AudioFileClip(str(audio_path))
            music_dur = max(dur - max(0.0, self.bgm_start), 0.0)
            
            # Preparar clip musical según API
            if MOVIEPY_NEW_API:
                music = self._process_audio_new_api(audio_raw, music_dur)
            else:
                music = self._process_audio_old_api(audio_raw, music_dur)
            
            # Componer y exportar
            final_audio = CompositeAudioClip([music])
            
            if MOVIEPY_NEW_API:
                final = video.with_audio(final_audio)
            else:
                final = video.set_audio(final_audio)
            
            final.write_videofile(
                str(out_path),
                codec="libx264",
                audio_codec="aac",
                fps=video.fps or 30,
                threads=4,
                preset="medium"
            )
            
            # Cerrar recursos
            final.close()
            final_audio.close()
            music.close()
            audio_raw.close()
            video.close()
            
            print(f"[BGM] Video con música generado: {out_path}")
            return str(out_path)
        
        except Exception as e:
            print(f"[BGM][ERROR] {e}")
            return video_path
    
    def _process_audio_new_api(self, audio_raw, music_dur):
        """
        Procesa audio con MoviePy 2.x.
        
        Args:
            audio_raw: Clip de audio sin procesar.
            music_dur: Duración deseada de la música.
        
        Returns:
            Clip de audio procesado.
        """
        music = audio_raw
        effects = []
        
        if self.bgm_mode == "loop":
            effects.append(AudioLoop(duration=music_dur))
        else:
            cut_to = min(audio_raw.duration, music_dur)
            music = audio_raw.subclip(0, cut_to)
        
        if self.bgm_volume is not None:
            effects.append(MultiplyVolume(float(self.bgm_volume)))
        
        if self.bgm_fadein and self.bgm_fadein > 0:
            effects.append(AudioFadeIn(min(self.bgm_fadein, music_dur)))
        
        if self.bgm_fadeout and self.bgm_fadeout > 0:
            effects.append(AudioFadeOut(min(self.bgm_fadeout, music_dur)))
        
        if self.bgm_start and self.bgm_start > 0:
            effects.append(AudioDelay(float(self.bgm_start)))
        
        if effects:
            music = self._apply_effects_new(music, effects)
        
        return music
    
    def _process_audio_old_api(self, audio_raw, music_dur):
        """
        Procesa audio con MoviePy 1.x.
        
        Args:
            audio_raw: Clip de audio sin procesar.
            music_dur: Duración deseada de la música.
        
        Returns:
            Clip de audio procesado.
        """
        if self.bgm_mode == "loop" and hasattr(afx, "audio_loop"):
            music = audio_raw.fx(afx.audio_loop, duration=music_dur)
        else:
            cut_to = min(audio_raw.duration, music_dur)
            music = audio_raw.subclip(0, cut_to)
        
        music = music.set_start(max(0.0, self.bgm_start))
        
        if self.bgm_volume is not None and hasattr(afx, "volumex"):
            music = music.fx(afx.volumex, float(self.bgm_volume))
        
        if self.bgm_fadein and self.bgm_fadein > 0 and hasattr(afx, "audio_fadein"):
            music = music.fx(afx.audio_fadein, min(self.bgm_fadein, music_dur))
        
        if self.bgm_fadeout and self.bgm_fadeout > 0 and hasattr(afx, "audio_fadeout"):
            music = music.fx(afx.audio_fadeout, min(self.bgm_fadeout, music_dur))
        
        return music
    
    @staticmethod
    def cleanup_temp_video(original_path: str, bgm_path: str):
        """
        Limpia archivos temporales después de añadir música.
        
        Args:
            original_path: Ruta al video original.
            bgm_path: Ruta al video con música.
        """
        import os
        
        if bgm_path != original_path:
            try:
                os.remove(original_path)
                os.replace(bgm_path, original_path)
                print(f"[CLEANUP] Reemplazado por versión con música: {original_path}")
            except Exception as e:
                print(f"[CLEANUP] No se pudo reemplazar/borrar archivos: {e}")




if __name__ == "__main__":
    pass
