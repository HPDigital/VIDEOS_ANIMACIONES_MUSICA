"""
Módulo de renderizado de animaciones.
Genera diferentes tipos de gráficas animadas a partir de datos económicos.
"""

import re
import gc
import textwrap
from pathlib import Path
from typing import Optional, Callable

import pandas as pd
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import seaborn as sns

from video_processor import VideoProcessor


class AnimationRenderer:
    """
    Renderiza múltiples tipos de animaciones a partir de un DataFrame de series temporales.
    """
    
    def __init__(
        self,
        df: pd.DataFrame,
        frase_buscada: str,
        videos_dir: Path,
        n_bars: int = 14,
        autor: str = "Autor",
        fuente: str = "Fuente",
        audio_credit: Optional[str] = None,
        pasos_por_periodo: int = 20,
        duracion_periodo_ms: int = 1500,
        dpi: int = 144,
        top_k_series: int = 14,
        bins_hist: int = 12,
        video_processor: Optional[VideoProcessor] = None,
        audio_path: Optional[str] = None
    ):
        """
        Inicializa el renderizador de animaciones.
        
        Args:
            df: DataFrame con índice=años, columnas=países, valores=indicador.
            frase_buscada: Descripción del indicador para títulos.
            videos_dir: Directorio donde guardar los videos.
            n_bars: Número de barras a mostrar en gráficos de barras.
            autor: Nombre del autor.
            fuente: Fuente de datos.
            audio_credit: Crédito del audio (opcional).
            pasos_por_periodo: Pasos de interpolación entre años.
            duracion_periodo_ms: Duración de cada periodo en milisegundos.
            dpi: Resolución de los videos.
            top_k_series: Número de series para gráficos de líneas.
            bins_hist: Número de bins para histogramas.
            video_processor: Procesador de video (opcional).
            audio_path: Ruta al archivo de audio (opcional).
        """
        self.df = df
        self.frase_buscada = frase_buscada
        self.videos_dir = Path(videos_dir)
        self.n_bars = n_bars
        self.autor = autor
        self.fuente = fuente
        self.audio_credit = audio_credit
        self.pasos_por_periodo = pasos_por_periodo
        self.duracion_periodo_ms = duracion_periodo_ms
        self.dpi = dpi
        self.top_k_series = top_k_series
        self.bins_hist = bins_hist
        self.video_processor = video_processor
        self.audio_path = audio_path
        
        # Asegurar que el directorio existe
        self.videos_dir.mkdir(parents=True, exist_ok=True)
    
    def _titulo_formateado(self) -> str:
        """Formatea el título con saltos de línea."""
        t = (self.frase_buscada or "").replace("$", r"\$")
        return "\n".join(textwrap.wrap(t, width=40))
    
    def _colors_map(self, items: list[str]) -> dict:
        """Crea un mapa de colores consistente para los items."""
        pal = sns.color_palette("tab20", n_colors=max(3, len(items)))
        color_map = {}
        for idx, name in enumerate(items):
            color_map[name] = pal[hash(name) % len(pal)]
        return color_map
    
    def _frames_interpolados(self, df: pd.DataFrame) -> list[tuple[int, pd.Series]]:
        """
        Interpola entre años consecutivos para suavidad.
        
        Args:
            df: DataFrame con datos.
        
        Returns:
            Lista de tuplas (año, serie).
        """
        years = df.index.to_list()
        frames: list[tuple[int, pd.Series]] = []
        S = max(1, int(self.pasos_por_periodo))
        
        for i in range(len(years) - 1):
            y0, y1 = years[i], years[i + 1]
            v0 = df.loc[y0]
            v1 = df.loc[y1]
            for s in range(S):
                alpha = s / float(S)
                v = v0 + alpha * (v1 - v0)
                frames.append((y0, v))
        frames.append((years[-1], df.loc[years[-1]]))
        return frames
    
    def _firma_fuente(self, fig):
        """Añade firma del autor y fuente al pie de la figura."""
        fig.text(
            0.99, 0.08, f"Author: {self.autor}", ha="right", va="bottom",
            fontsize=8, color="gray", alpha=0.6
        )
        fig.text(
            0.99, 0.05, f"Source: {self.fuente}", ha="right", va="bottom",
            fontsize=6, color="gray", alpha=0.4
        )
        if self.audio_credit:
            fig.text(
                0.99, 0.02, f"Audio: {self.audio_credit}", ha="right", va="bottom",
                fontsize=6, color="gray", alpha=0.4
            )
    
    def _anno_corner(self, ax, year: int, x=0.98, y=0.05, va="bottom"):
        """Añade anotación del año en la esquina del gráfico."""
        ax.text(
            x, y, f"{year}", transform=ax.transAxes,
            ha="right", va=va, fontsize=18, fontweight="bold"
        )
    
    def _salida_path(self, default_name: str) -> str:
        """Genera la ruta de salida para un video."""
        from data_processor import DataProcessor
        var_filename = re.sub(
            r"\s+", "_", 
            DataProcessor.normaliza_txt(default_name).strip()
        )
        return str(self.videos_dir / f"{var_filename}.mp4")
    
    def _anim_save(self, fig, anim, salida_mp4: str, fps: Optional[int] = None):
        """
        Guarda la animación y añade música si está configurada.
        
        Args:
            fig: Figura de matplotlib.
            anim: Animación.
            salida_mp4: Ruta de salida.
            fps: Frames por segundo (opcional).
        """
        if fps is None:
            frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
            fps = max(1, int(round(1000.0 / frame_ms)))
        
        writer = animation.FFMpegWriter(fps=fps, metadata={"artist": self.autor})
        anim.save(salida_mp4, writer=writer, dpi=self.dpi)
        plt.close(fig)
        print(f"Animación guardada en: {salida_mp4}")
        
        # Añadir música si está configurada
        if self.video_processor and self.audio_path:
            out_with_bgm = self.video_processor.add_bgm_to_video(
                salida_mp4, 
                self.audio_path
            )
            if out_with_bgm != salida_mp4:
                VideoProcessor.cleanup_temp_video(salida_mp4, out_with_bgm)
    
    # =================== TIPOS DE ANIMACIONES ===================
    
    def render_hist_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de histograma."""
        years = self.df.index.to_list()
        salida_mp4 = self._salida_path(self.frase_buscada + "_hist")
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(years))
            ax.clear()
            ax.grid(alpha=0.3)
            year = years[i]
            vals = self.df.loc[year].dropna().values
            sns.histplot(vals, bins=self.bins_hist, kde=False, ax=ax)
            ax.set_ylabel("Frequency")
            ax.set_xlabel("Value")
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms
        anim = animation.FuncAnimation(
            fig, update, frames=len(years), 
            interval=frame_ms, blit=False, repeat=False
        )
        fps = max(1, int(round(1000.0 / frame_ms)))
        self._anim_save(fig, anim, salida_mp4, fps=fps)
        return salida_mp4
    
    def render_bar_vertical_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de barras verticales."""
        df = self.df.copy()
        salida_mp4 = self._salida_path(self.frase_buscada + "_bar")
        
        if self.n_bars:
            top_cols = df.mean().sort_values(ascending=False).head(self.n_bars).index
            df = df[top_cols]
        
        frames = self._frames_interpolados(df)
        color_map = self._colors_map(list(df.columns))
        global_max = max(1e-12, float(np.nanmax(df.values)))
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(frames))
            ax.clear()
            ax.grid(axis='y', alpha=0.2)
            year, series = frames[i]
            s = series.fillna(0.0).astype(float)
            s = s.sort_values(ascending=False)
            colors = [color_map.get(c, 'C0') for c in s.index]
            ax.bar(s.index, s.values, color=colors)
            ax.set_ylim(0, global_max * 1.05)
            ax.set_xticks(range(len(s.index)))
            ax.set_xticklabels(s.index, rotation=45, ha='right', fontsize=9)
            for x, v in zip(range(len(s)), s.values):
                ax.text(x, v*1.01, f"{v:,.0f}", ha='center', va='bottom', fontsize=9)
            self._anno_corner(ax, year, y=0.95, va="top")
            return []
        
        frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
        anim = animation.FuncAnimation(
            fig, update, frames=len(frames), 
            interval=frame_ms, blit=False, repeat=False
        )
        self._anim_save(fig, anim, salida_mp4)
        return salida_mp4
    
    def render_barh_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de barras horizontales."""
        df = self.df.copy()
        salida_mp4 = self._salida_path(self.frase_buscada + "_barh")
        
        frames = self._frames_interpolados(df)
        color_map = self._colors_map(list(df.columns))
        global_max = max(1e-12, float(np.nanmax(df.values)))
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(frames))
            ax.clear()
            ax.set_xlim(0, global_max * 1.05)
            ax.grid(axis='x', alpha=0.2)
            year, series = frames[i]
            s = series.fillna(0.0).astype(float)
            top = s.sort_values(ascending=False).head(self.n_bars)[::-1]
            colors = [color_map.get(k, 'C0') for k in top.index]
            bars = ax.barh(range(len(top)), top.values, tick_label=top.index, color=colors)
            for bar, val in zip(bars, top.values):
                ax.text(
                    bar.get_width() * 1.01, bar.get_y() + bar.get_height()/2, 
                    f"{val:,.0f}", va='center', ha='left', fontsize=10
                )
            ax.tick_params(axis='y', labelsize=10)
            ax.tick_params(axis='x', labelsize=9)
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
        anim = animation.FuncAnimation(
            fig, update, frames=len(frames), 
            interval=frame_ms, blit=False, repeat=False
        )
        self._anim_save(fig, anim, salida_mp4)
        return salida_mp4
    
    def render_line_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de líneas."""
        df = self.df.copy()
        if self.top_k_series:
            sel = df.mean().sort_values(ascending=False).head(self.top_k_series).index
            df = df[sel]
        salida_mp4 = self._salida_path(self.frase_buscada + "_line")
        
        frames = self._frames_interpolados(df)
        color_map = self._colors_map(list(df.columns))
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        ax.grid(alpha=0.3)
        ax.set_xlim(df.index.min(), df.index.max())
        ymin, ymax = np.nanmin(df.values), np.nanmax(df.values)
        pad = 0.05 * (ymax - ymin if ymax > ymin else 1.0)
        ax.set_ylim(ymin - pad, ymax + pad)
        
        lines = {
            c: ax.plot([], [], label=c, lw=2, color=color_map[c])[0] 
            for c in df.columns
        }
        ax.legend(loc="upper left", fontsize=8, ncol=2)
        anno = ax.text(
            0.98, 0.05, "", transform=ax.transAxes, 
            ha="right", va="bottom", fontsize=18, fontweight="bold"
        )
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(frames))
            year, _ = frames[i]
            xs = df.index.values[df.index.values <= year]
            for c in df.columns:
                ys = df.loc[df.index <= year, c].values
                lines[c].set_data(xs, ys)
            anno.set_text(str(year))
            return list(lines.values()) + [anno]
        
        frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
        anim = animation.FuncAnimation(
            fig, update, frames=len(frames), 
            interval=frame_ms, blit=False, repeat=False
        )
        self._anim_save(fig, anim, salida_mp4)
        return salida_mp4
    
    def render_kde_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de KDE (densidad)."""
        years = self.df.index.to_list()
        salida_mp4 = self._salida_path(self.frase_buscada + "_kde")
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        x_min, x_max = np.nanmin(self.df.values), np.nanmax(self.df.values)
        if not np.isfinite(x_min): x_min = 0
        if not np.isfinite(x_max): x_max = 1
        margin = 0.05 * (x_max - x_min if x_max > x_min else 1.0)
        ax.set_xlim(x_min - margin, x_max + margin)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(years))
            ax.clear()
            ax.grid(alpha=0.3)
            year = years[i]
            vals = self.df.loc[year].dropna().values
            if len(vals) > 1:
                sns.kdeplot(vals, ax=ax, fill=True, common_norm=False, linewidth=2)
            ax.set_xlabel("Value")
            ax.set_ylabel("Density")
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms
        anim = animation.FuncAnimation(
            fig, update, frames=len(years), 
            interval=frame_ms, blit=False, repeat=False
        )
        fps = max(1, int(round(1000.0 / frame_ms)))
        self._anim_save(fig, anim, salida_mp4, fps=fps)
        return salida_mp4
    
    def render_area_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de área."""
        df = self.df.copy()
        if self.top_k_series:
            sel = df.mean().sort_values(ascending=False).head(self.top_k_series).index
            df = df[sel]
        salida_mp4 = self._salida_path(self.frase_buscada + "_area")
        
        frames = self._frames_interpolados(df)
        color_map = self._colors_map(list(df.columns))
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        ax.grid(alpha=0.3)
        ax.set_xlim(df.index.min(), df.index.max())
        ymin, ymax = np.nanmin(df.values), np.nanmax(df.values)
        pad = 0.05 * (ymax - ymin if ymax > ymin else 1.0)
        ax.set_ylim(ymin - pad, ymax + pad)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(frames))
            ax.clear()
            ax.grid(alpha=0.3)
            year, _ = frames[i]
            xs = df.index.values[df.index.values <= year]
            for c in df.columns:
                ys = df.loc[df.index <= year, c].values
                ax.fill_between(
                    xs, ys, step=None, alpha=0.35, 
                    color=color_map[c], label=c
                )
                ax.plot(xs, ys, color=color_map[c], lw=1.8)
            ax.legend(loc="upper left", fontsize=8, ncol=2)
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
        anim = animation.FuncAnimation(
            fig, update, frames=len(frames), 
            interval=frame_ms, blit=False, repeat=False
        )
        self._anim_save(fig, anim, salida_mp4)
        return salida_mp4
    
    def render_step_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de escalera."""
        df = self.df.copy()
        if self.top_k_series:
            sel = df.mean().sort_values(ascending=False).head(self.top_k_series).index
            df = df[sel]
        salida_mp4 = self._salida_path(self.frase_buscada + "_step")
        
        frames = self._frames_interpolados(df)
        color_map = self._colors_map(list(df.columns))
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        ax.grid(alpha=0.3)
        ax.set_xlim(df.index.min(), df.index.max())
        ymin, ymax = np.nanmin(df.values), np.nanmax(df.values)
        pad = 0.05 * (ymax - ymin if ymax > ymin else 1.0)
        ax.set_ylim(ymin - pad, ymax + pad)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(frames))
            ax.clear()
            ax.grid(alpha=0.3)
            year, _ = frames[i]
            xs = df.index.values[df.index.values <= year]
            for c in df.columns:
                ys = df.loc[df.index <= year, c].values
                ax.step(xs, ys, where="post", color=color_map[c], lw=2, label=c)
            ax.legend(loc="upper left", fontsize=8, ncol=2)
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms / max(1, self.pasos_por_periodo)
        anim = animation.FuncAnimation(
            fig, update, frames=len(frames), 
            interval=frame_ms, blit=False, repeat=False
        )
        self._anim_save(fig, anim, salida_mp4)
        return salida_mp4
    
    def render_rug_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de rug plot."""
        years = self.df.index.to_list()
        salida_mp4 = self._salida_path(self.frase_buscada + "_rug")
        
        fig, ax = plt.subplots(figsize=(8, 3.2))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=13, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.80)
        
        x_min, x_max = np.nanmin(self.df.values), np.nanmax(self.df.values)
        if not np.isfinite(x_min): x_min = 0
        if not np.isfinite(x_max): x_max = 1
        margin = 0.05 * (x_max - x_min if x_max > x_min else 1.0)
        ax.set_xlim(x_min - margin, x_max + margin)
        ax.set_yticks([])
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(years))
            ax.clear()
            ax.grid(False)
            year = years[i]
            vals = self.df.loc[year].dropna().values
            if len(vals) >= 1:
                sns.rugplot(vals, height=0.15, ax=ax)
            ax.set_yticks([])
            ax.set_xlabel("Value")
            self._anno_corner(ax, year, y=0.15)
            return []
        
        frame_ms = self.duracion_periodo_ms
        anim = animation.FuncAnimation(
            fig, update, frames=len(years), 
            interval=frame_ms, blit=False, repeat=False
        )
        fps = max(1, int(round(1000.0 / frame_ms)))
        self._anim_save(fig, anim, salida_mp4, fps=fps)
        return salida_mp4
    
    def render_ecdf_race(self, progress_callback: Optional[Callable] = None) -> str:
        """Genera animación de ECDF."""
        years = self.df.index.to_list()
        salida_mp4 = self._salida_path(self.frase_buscada + "_ecdf")
        
        fig, ax = plt.subplots(figsize=(8, 5))
        self._firma_fuente(fig)
        titulo_env = self._titulo_formateado()
        if titulo_env.strip():
            fig.suptitle(titulo_env, fontsize=14, fontweight="bold", ha="center")
            fig.subplots_adjust(top=0.82)
        
        x_min, x_max = np.nanmin(self.df.values), np.nanmax(self.df.values)
        if not np.isfinite(x_min): x_min = 0
        if not np.isfinite(x_max): x_max = 1
        margin = 0.05 * (x_max - x_min if x_max > x_min else 1.0)
        ax.set_xlim(x_min - margin, x_max + margin)
        ax.set_ylim(0, 1.05)
        
        def update(i):
            if progress_callback:
                progress_callback(i, len(years))
            ax.clear()
            ax.grid(alpha=0.3)
            year = years[i]
            vals = self.df.loc[year].dropna().values
            if len(vals) >= 1:
                sns.ecdfplot(vals, ax=ax)
            ax.set_xlabel("Value")
            ax.set_ylabel("F(x)")
            self._anno_corner(ax, year)
            return []
        
        frame_ms = self.duracion_periodo_ms
        anim = animation.FuncAnimation(
            fig, update, frames=len(years), 
            interval=frame_ms, blit=False, repeat=False
        )
        fps = max(1, int(round(1000.0 / frame_ms)))
        self._anim_save(fig, anim, salida_mp4, fps=fps)
        return salida_mp4
    
    @staticmethod
    def cleanup():
        """Limpia recursos de matplotlib."""
        try:
            plt.close('all')
        except Exception:
            pass
        gc.collect()




if __name__ == "__main__":
    pass
