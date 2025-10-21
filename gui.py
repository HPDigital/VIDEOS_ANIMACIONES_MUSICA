"""
Interfaz gráfica para el generador de animaciones económicas.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
from pathlib import Path
import sys
import traceback

from config import Config
from data_processor import DataProcessor
from animation_renderer import AnimationRenderer
from video_processor import VideoProcessor


class AnimationGUI:
    """
    Interfaz gráfica principal para generar animaciones.
    """
    
    def __init__(self, root):
        """
        Inicializa la interfaz gráfica.
        
        Args:
            root: Ventana raíz de tkinter.
        """
        self.root = root
        self.root.title("Generador de Animaciones Económicas")
        self.root.geometry("900x750")
        
        # Variables
        self.processing = False
        self.df_final = None
        
        # Configurar estilo
        self.setup_style()
        
        # Crear interfaz
        self.create_widgets()
        
        # Cargar configuración inicial
        self.load_initial_config()
    
    def setup_style(self):
        """Configura el estilo visual de la interfaz."""
        style = ttk.Style()
        style.theme_use('clam')  # Tema moderno
        
        # Colores
        bg_color = "#f0f0f0"
        accent_color = "#2196F3"
        
        style.configure("Title.TLabel", font=("Arial", 14, "bold"), foreground=accent_color)
        style.configure("Subtitle.TLabel", font=("Arial", 10, "bold"))
        style.configure("TButton", font=("Arial", 9))
        style.configure("Action.TButton", font=("Arial", 10, "bold"))
    
    def create_widgets(self):
        """Crea todos los widgets de la interfaz."""
        # Crear notebook (pestañas) - ocupar toda la ventana
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Pestaña 1: Configuración
        config_frame = ttk.Frame(notebook)
        notebook.add(config_frame, text="⚙️ Configuración")
        self.create_config_tab(config_frame)
        
        # Pestaña 2: Generación
        generation_frame = ttk.Frame(notebook)
        notebook.add(generation_frame, text="🎬 Generación")
        self.create_generation_tab(generation_frame)
        
        # Pestaña 3: Log
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="📋 Log")
        self.create_log_tab(log_frame)
    
    def create_config_tab(self, parent):
        """Crea la pestaña de configuración."""
        # Frame principal sin scroll para ocupar todo el espacio
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # --- Sección: Datos ---
        datos_frame = ttk.LabelFrame(main_frame, text="📁 Datos", padding=10)
        datos_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        ttk.Label(datos_frame, text="Carpeta de datos:").grid(row=0, column=0, sticky='w', pady=2)
        self.datos_dir_var = tk.StringVar(value=str(Config.DATOS_DIR))
        ttk.Entry(datos_frame, textvariable=self.datos_dir_var, width=50).grid(row=0, column=1, padx=5)
        ttk.Button(datos_frame, text="...", width=3, command=self.browse_datos_dir).grid(row=0, column=2)
        
        ttk.Label(datos_frame, text="Frase a buscar:").grid(row=1, column=0, sticky='w', pady=2)
        self.frase_var = tk.StringVar(value=Config.FRASE_BUSCADA)
        ttk.Entry(datos_frame, textvariable=self.frase_var, width=50).grid(row=1, column=1, columnspan=2, padx=5, pady=2)
        
        # --- Sección: Audio ---
        audio_frame = ttk.LabelFrame(main_frame, text="🎵 Audio", padding=10)
        audio_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.use_audio_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(audio_frame, text="Añadir música de fondo", 
                       variable=self.use_audio_var, command=self.toggle_audio).grid(row=0, column=0, columnspan=3, sticky='w')
        
        ttk.Label(audio_frame, text="Archivo de audio:").grid(row=1, column=0, sticky='w', pady=2)
        self.audio_file_var = tk.StringVar()
        self.audio_combo = ttk.Combobox(audio_frame, textvariable=self.audio_file_var, width=47)
        self.audio_combo.grid(row=1, column=1, columnspan=2, padx=5, pady=2)
        
        ttk.Label(audio_frame, text="Crédito de audio:").grid(row=2, column=0, sticky='w', pady=2)
        self.audio_credit_var = tk.StringVar(value="Music by Artist from Pixabay")
        ttk.Entry(audio_frame, textvariable=self.audio_credit_var, width=50).grid(row=2, column=1, columnspan=2, padx=5, pady=2)
        
        ttk.Label(audio_frame, text="Modo:").grid(row=3, column=0, sticky='w', pady=2)
        self.bgm_mode_var = tk.StringVar(value=Config.BGM_MODE)
        mode_combo = ttk.Combobox(audio_frame, textvariable=self.bgm_mode_var, values=["loop", "cut"], width=15, state='readonly')
        mode_combo.grid(row=3, column=1, sticky='w', padx=5, pady=2)
        
        ttk.Label(audio_frame, text="Volumen (0-1):").grid(row=4, column=0, sticky='w', pady=2)
        self.bgm_volume_var = tk.StringVar(value=str(Config.BGM_VOLUME))
        ttk.Entry(audio_frame, textvariable=self.bgm_volume_var, width=15).grid(row=4, column=1, sticky='w', padx=5, pady=2)
        
        # --- Sección: Autor y Fuente ---
        author_frame = ttk.LabelFrame(main_frame, text="✍️ Autor y Fuente", padding=10)
        author_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        ttk.Label(author_frame, text="Autor:").grid(row=0, column=0, sticky='w', pady=2)
        self.autor_var = tk.StringVar(value=Config.AUTOR)
        ttk.Entry(author_frame, textvariable=self.autor_var, width=50).grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(author_frame, text="Fuente:").grid(row=1, column=0, sticky='w', pady=2)
        self.fuente_var = tk.StringVar(value=Config.FUENTE)
        ttk.Entry(author_frame, textvariable=self.fuente_var, width=50).grid(row=1, column=1, padx=5, pady=2)
        
        # --- Sección: Parámetros de Animación ---
        anim_frame = ttk.LabelFrame(main_frame, text="🎨 Parámetros de Animación", padding=10)
        anim_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        params = [
            ("N° de barras:", Config.N_BARS, 'n_bars_var'),
            ("Pasos por período:", Config.PASOS_POR_PERIODO, 'pasos_var'),
            ("Duración período (ms):", Config.DURACION_PERIODO_MS, 'duracion_var'),
            ("DPI:", Config.DPI, 'dpi_var'),
            ("Top K series:", Config.TOP_K_SERIES, 'top_k_var'),
            ("Bins histograma:", Config.BINS_HIST, 'bins_var'),
        ]
        
        for i, (label, default, var_name) in enumerate(params):
            ttk.Label(anim_frame, text=label).grid(row=i, column=0, sticky='w', pady=2)
            var = tk.StringVar(value=str(default))
            setattr(self, var_name, var)
            ttk.Entry(anim_frame, textvariable=var, width=15).grid(row=i, column=1, sticky='w', padx=5, pady=2)
        
        # --- Botones de acción ---
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', padx=5, pady=5)
        
        # --- BOTÓN PLAY PRINCIPAL ---
        play_main_frame = ttk.Frame(main_frame)
        play_main_frame.pack(fill='both', expand=True, pady=10)
        
        # Botón PLAY grande y central
        self.play_main_btn = tk.Button(
            play_main_frame,
            text="▶ PLAY",
            command=self.start_generation,
            font=("Arial", 28, "bold"),
            bg="#4CAF50",
            fg="white",
            width=20,
            height=3,
            relief="raised",
            bd=8,
            cursor="hand2"
        )
        self.play_main_btn.pack(expand=True, pady=20)
        
        # Botón STOP
        self.stop_main_btn = tk.Button(
            play_main_frame,
            text="⏹ STOP",
            command=self.stop_generation,
            font=("Arial", 16, "bold"),
            bg="#F44336",
            fg="white",
            width=15,
            height=1,
            relief="raised",
            bd=5,
            cursor="hand2",
            state='disabled'
        )
        self.stop_main_btn.pack(pady=10)
        
        ttk.Button(button_frame, text="💾 Guardar Configuración", 
                  command=self.save_config, style="Action.TButton").pack(side='left', padx=5)
        ttk.Button(button_frame, text="🔄 Restaurar Valores", 
                  command=self.load_initial_config, style="Action.TButton").pack(side='left', padx=5)
    
    def create_generation_tab(self, parent):
        """Crea la pestaña de generación."""
        # Frame superior: Info
        info_frame = ttk.LabelFrame(parent, text="ℹ️ Información", padding=10)
        info_frame.pack(fill='x', padx=10, pady=5)
        
        self.info_label = ttk.Label(info_frame, text="Listo para procesar datos", 
                                     font=("Arial", 10))
        self.info_label.pack()
        
        # Frame medio: Tipos de animación
        types_frame = ttk.LabelFrame(parent, text="🎬 Tipos de Animación", padding=10)
        types_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Crear checkboxes para cada tipo
        self.animation_types = {
            'hist': ('Histograma', tk.BooleanVar(value=False)),
            'bar': ('Barras Verticales', tk.BooleanVar(value=True)),
            'barh': ('Barras Horizontales', tk.BooleanVar(value=True)),
            'line': ('Líneas', tk.BooleanVar(value=True)),
            'kde': ('KDE (Densidad)', tk.BooleanVar(value=False)),
            'area': ('Área', tk.BooleanVar(value=False)),
            'step': ('Escalera', tk.BooleanVar(value=False)),
            'rug': ('Rug Plot', tk.BooleanVar(value=False)),
            'ecdf': ('ECDF', tk.BooleanVar(value=False)),
        }
        
        row = 0
        col = 0
        for key, (label, var) in self.animation_types.items():
            ttk.Checkbutton(types_frame, text=label, variable=var).grid(
                row=row, column=col, sticky='w', padx=10, pady=3
            )
            col += 1
            if col > 2:
                col = 0
                row += 1
        
        # Botones de selección rápida
        quick_frame = ttk.Frame(types_frame)
        quick_frame.grid(row=row+1, column=0, columnspan=3, pady=10)
        
        ttk.Button(quick_frame, text="Seleccionar Todos", 
                  command=self.select_all_animations).pack(side='left', padx=5)
        ttk.Button(quick_frame, text="Deseleccionar Todos", 
                  command=self.deselect_all_animations).pack(side='left', padx=5)
        
        # Frame inferior: Progreso y acciones
        progress_frame = ttk.LabelFrame(parent, text="📊 Progreso", padding=10)
        progress_frame.pack(fill='x', padx=10, pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="Esperando...")
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(progress_frame, mode='indeterminate', length=400)
        self.progress_bar.pack(pady=5)
        
        # Botón de generación - PLAY PROMINENTE
        action_frame = ttk.Frame(parent)
        action_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Frame central para el botón PLAY grande
        play_frame = ttk.Frame(action_frame)
        play_frame.pack(expand=True)
        
        # Botón PLAY grande y llamativo
        self.play_btn = tk.Button(
            play_frame,
            text="▶ PLAY",
            command=self.start_generation,
            font=("Arial", 24, "bold"),
            bg="#4CAF50",
            fg="white",
            width=15,
            height=2,
            relief="raised",
            bd=5,
            cursor="hand2"
        )
        self.play_btn.pack(pady=10)
        
        # Botones secundarios más pequeños
        controls_frame = ttk.Frame(action_frame)
        controls_frame.pack(pady=5)
        
        self.stop_btn = ttk.Button(controls_frame, text="⏹ STOP", 
                                   command=self.stop_generation, 
                                   state='disabled',
                                   style="Action.TButton")
        self.stop_btn.pack(side='left', padx=5)
    
    def create_log_tab(self, parent):
        """Crea la pestaña de log."""
        # Crear área de texto con scroll
        self.log_text = scrolledtext.ScrolledText(parent, wrap=tk.WORD, 
                                                   height=30, state='disabled',
                                                   font=("Consolas", 9))
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Botones
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(button_frame, text="🗑️ Limpiar Log", 
                  command=self.clear_log).pack(side='left', padx=5)
        ttk.Button(button_frame, text="💾 Guardar Log", 
                  command=self.save_log).pack(side='left', padx=5)
    
    # --- Métodos de utilidad ---
    
    def browse_datos_dir(self):
        """Abre diálogo para seleccionar carpeta de datos."""
        folder = filedialog.askdirectory(initialdir=self.datos_dir_var.get())
        if folder:
            self.datos_dir_var.set(folder)
    
    def toggle_audio(self):
        """Habilita/deshabilita controles de audio."""
        state = 'readonly' if self.use_audio_var.get() else 'disabled'
        self.audio_combo.config(state=state)
    
    def load_initial_config(self):
        """Carga la configuración inicial."""
        # Cargar archivos de audio disponibles
        audio_files = Config.get_available_audio_files()
        self.audio_combo['values'] = audio_files
        if audio_files:
            self.audio_file_var.set(audio_files[0])
        
        self.log("✅ Configuración cargada")
    
    def save_config(self):
        """Guarda la configuración (placeholder)."""
        messagebox.showinfo("Información", 
                          "Para guardar permanentemente la configuración, "
                          "edite el archivo .env")
    
    def select_all_animations(self):
        """Selecciona todos los tipos de animación."""
        for _, var in self.animation_types.values():
            var.set(True)
    
    def deselect_all_animations(self):
        """Deselecciona todos los tipos de animación."""
        for _, var in self.animation_types.values():
            var.set(False)
    
    def log(self, message):
        """Añade un mensaje al log."""
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
        try:
            print(message)  # También imprimir en consola
        except UnicodeEncodeError:
            # Manejar emojis en consola Windows
            print(message.encode('ascii', 'replace').decode('ascii'))
    
    def clear_log(self):
        """Limpia el log."""
        self.log_text.config(state='normal')
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state='disabled')
    
    def save_log(self):
        """Guarda el log en un archivo."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(self.log_text.get(1.0, tk.END))
            messagebox.showinfo("Éxito", f"Log guardado en: {file_path}")
    
    # --- Métodos de generación ---
    
    def start_generation(self):
        """Inicia el proceso de generación en un thread separado."""
        if self.processing:
            return
        
        # Validar que se haya seleccionado al menos un tipo
        selected = [k for k, (_, v) in self.animation_types.items() if v.get()]
        if not selected:
            messagebox.showwarning("Advertencia", 
                                 "Debe seleccionar al menos un tipo de animación")
            return
        
        # Validar FFmpeg
        if not Config.validate_ffmpeg():
            messagebox.showerror("Error", 
                               f"FFmpeg no encontrado en: {Config.FFMPEG_PATH}\n"
                               "Por favor, instale FFmpeg o ajuste la ruta en .env")
            return
        
        self.processing = True
        self.play_btn.config(state='disabled')
        self.play_main_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.stop_main_btn.config(state='normal')
        self.progress_bar.start(10)
        
        # Ejecutar en thread separado
        thread = threading.Thread(target=self.generate_animations, daemon=True)
        thread.start()
    
    def stop_generation(self):
        """Detiene el proceso de generación (placeholder)."""
        self.processing = False
        self.log("⚠️ Deteniendo proceso...")
    
    def generate_animations(self):
        """Genera las animaciones (ejecutado en thread separado)."""
        try:
            self.log("=" * 60)
            self.log("🚀 Iniciando generación de animaciones")
            self.log("=" * 60)
            
            # 1. Procesar datos
            self.log("\n📊 Procesando datos...")
            self.update_info("Procesando datos...")
            
            processor = DataProcessor(
                carpeta_datos=Path(self.datos_dir_var.get()),
                frase_buscada=self.frase_var.get()
            )
            
            self.df_final = processor.construir_df_final(
                progress_callback=self.data_progress_callback
            )
            
            self.log(f"✅ Datos procesados: {self.df_final.shape[0]} años, "
                    f"{self.df_final.shape[1]} países")
            
            # Preparar datos
            df_prepared = DataProcessor.prepara_datos(self.df_final)
            
            # 2. Configurar procesador de video
            video_processor = None
            audio_path = None
            
            if self.use_audio_var.get():
                audio_file = self.audio_file_var.get()
                if audio_file:
                    audio_path = str(Config.MUSICA_DIR / audio_file)
                    video_processor = VideoProcessor(
                        bgm_mode=self.bgm_mode_var.get(),
                        bgm_volume=float(self.bgm_volume_var.get()),
                        bgm_start=Config.BGM_START,
                        bgm_fadein=Config.BGM_FADEIN,
                        bgm_fadeout=Config.BGM_FADEOUT,
                        bgm_suffix=Config.BGM_SUFFIX,
                        bgm_overwrite=Config.BGM_OVERWRITE
                    )
            
            # 3. Crear renderizador
            renderer = AnimationRenderer(
                df=df_prepared,
                frase_buscada=self.frase_var.get(),
                videos_dir=Config.VIDEOS_DIR,
                n_bars=int(self.n_bars_var.get()),
                autor=self.autor_var.get(),
                fuente=self.fuente_var.get(),
                audio_credit=self.audio_credit_var.get() if self.use_audio_var.get() else None,
                pasos_por_periodo=int(self.pasos_var.get()),
                duracion_periodo_ms=int(self.duracion_var.get()),
                dpi=int(self.dpi_var.get()),
                top_k_series=int(self.top_k_var.get()),
                bins_hist=int(self.bins_var.get()),
                video_processor=video_processor,
                audio_path=audio_path
            )
            
            # 4. Generar animaciones seleccionadas
            selected = {k: v for k, (_, v) in self.animation_types.items() if v.get()}
            total = len(selected)
            
            render_methods = {
                'hist': renderer.render_hist_race,
                'bar': renderer.render_bar_vertical_race,
                'barh': renderer.render_barh_race,
                'line': renderer.render_line_race,
                'kde': renderer.render_kde_race,
                'area': renderer.render_area_race,
                'step': renderer.render_step_race,
                'rug': renderer.render_rug_race,
                'ecdf': renderer.render_ecdf_race,
            }
            
            for idx, (key, _) in enumerate(selected.items(), 1):
                if not self.processing:
                    self.log("⚠️ Proceso detenido por el usuario")
                    break
                
                name = self.animation_types[key][0]
                self.log(f"\n🎬 Generando {name} ({idx}/{total})...")
                self.update_info(f"Generando {name} ({idx}/{total})...")
                
                try:
                    output = render_methods[key]()
                    self.log(f"✅ {name} completado: {output}")
                except Exception as e:
                    self.log(f"❌ Error en {name}: {str(e)}")
                    self.log(traceback.format_exc())
            
            # 5. Finalizar
            AnimationRenderer.cleanup()
            
            self.log("\n" + "=" * 60)
            self.log("🎉 Proceso completado!")
            self.log("=" * 60)
            self.update_info("✅ Proceso completado")
            
            messagebox.showinfo("Éxito", 
                              f"Animaciones generadas exitosamente en:\n{Config.VIDEOS_DIR}")
        
        except Exception as e:
            error_msg = f"❌ ERROR: {str(e)}"
            self.log(error_msg)
            self.log(traceback.format_exc())
            messagebox.showerror("Error", error_msg)
            self.update_info("❌ Error en el proceso")
        
        finally:
            # Restaurar estado
            self.processing = False
            self.root.after(0, self.reset_ui)
    
    def data_progress_callback(self, filename, status, current, total):
        """Callback para progreso de procesamiento de datos."""
        self.log(f"  [{current}/{total}] {filename}: {status}")
    
    def update_info(self, text):
        """Actualiza el label de información."""
        self.root.after(0, lambda: self.info_label.config(text=text))
    
    def reset_ui(self):
        """Restaura el estado de la UI después de la generación."""
        self.progress_bar.stop()
        self.play_btn.config(state='normal')
        self.play_main_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.stop_main_btn.config(state='disabled')


def main():
    """Función principal para ejecutar la GUI."""
    root = tk.Tk()
    app = AnimationGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()


