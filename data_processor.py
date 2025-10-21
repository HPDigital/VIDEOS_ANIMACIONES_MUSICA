"""
Módulo de procesamiento de datos económicos.
Maneja la lectura y procesamiento de archivos Excel con datos de múltiples países.
"""

import re
import unicodedata
from pathlib import Path
from typing import Optional

import pandas as pd
import numpy as np


class DataProcessor:
    """
    Procesa archivos Excel con datos económicos y construye un DataFrame unificado.
    """
    
    def __init__(self, carpeta_datos: Path, frase_buscada: str):
        """
        Inicializa el procesador de datos.
        
        Args:
            carpeta_datos: Ruta a la carpeta con archivos Excel.
            frase_buscada: Descripción del indicador a buscar.
        """
        self.carpeta_datos = Path(carpeta_datos)
        self.frase_buscada = frase_buscada
        self._archivos: list[Path] = []
    
    @staticmethod
    def normaliza_txt(s: str) -> str:
        """
        Normaliza texto para comparaciones (minúsculas, sin acentos, etc.).
        
        Args:
            s: Texto a normalizar.
        
        Returns:
            Texto normalizado.
        """
        if s is None:
            return ""
        if not isinstance(s, str):
            s = str(s)
        s = s.strip().lower()
        s = unicodedata.normalize("NFKD", s)
        s = "".join(ch for ch in s if not unicodedata.combining(ch))
        s = s.replace("_", " ").replace("-", " ")
        s = " ".join(s.split())
        return s
    
    @staticmethod
    def _nombre_col_indicator(cols) -> str:
        """
        Encuentra la columna que contiene el nombre del indicador.
        
        Args:
            cols: Lista de nombres de columnas.
        
        Returns:
            Nombre de la columna de indicador.
        
        Raises:
            ValueError: Si no se encuentra la columna.
        """
        candidatos = {
            "indicator name", "indicatorname", 
            "nombre del indicador", "nombre indicador"
        }
        for col in cols:
            norm = DataProcessor.normaliza_txt(col)
            if norm in candidatos or ("indicator" in norm and "name" in norm):
                return col
            if "nombre" in norm and "indicador" in norm:
                return col
        raise ValueError(
            f"No se encontró columna equivalente a 'indicator name'. "
            f"Columnas: {list(cols)}"
        )
    
    @staticmethod
    def _autodetecta_header(path_excel: Path, sheet_name=None, max_busqueda=10) -> int:
        """
        Detecta automáticamente la fila de encabezado en el Excel.
        
        Args:
            path_excel: Ruta al archivo Excel.
            sheet_name: Nombre de la hoja (opcional).
            max_busqueda: Máximo de filas a buscar.
        
        Returns:
            Índice de la fila de encabezado.
        """
        tmp = pd.read_excel(
            path_excel, 
            sheet_name=sheet_name, 
            header=None, 
            nrows=max_busqueda
        )
        for i in range(min(max_busqueda, tmp.shape[0])):
            fila = tmp.iloc[i].astype(str).tolist()
            fila_norm = [DataProcessor.normaliza_txt(x) for x in fila]
            for celda in fila_norm:
                if ("indicator" in celda and "name" in celda) or \
                   ("nombre" in celda and "indicador" in celda):
                    return i
        return 0
    
    @staticmethod
    def _elegir_hoja(path_excel: Path):
        """
        Elige la hoja apropiada del Excel (prioriza 'Data').
        
        Args:
            path_excel: Ruta al archivo Excel.
        
        Returns:
            Nombre de la hoja seleccionada.
        """
        xls = pd.ExcelFile(path_excel)
        if not xls.sheet_names:
            return None
        for s in xls.sheet_names:
            if DataProcessor.normaliza_txt(s) == "data":
                return s
        return xls.sheet_names[0]
    
    @staticmethod
    def _tokens_indicador(descripcion: str) -> dict:
        """
        Extrae tokens y características del indicador buscado.
        
        Args:
            descripcion: Descripción del indicador.
        
        Returns:
            Diccionario con tokens y flags.
        """
        d = DataProcessor.normaliza_txt(descripcion)
        stop = {
            "de", "del", "la", "el", "los", "las", "y", "o", "u", "en", 
            "con", "por", "para", "a", "al", "que", "se", "un", "una", 
            "(%", "%)", "(", ")", "total", "indice", "tasa", "porcentaje", 
            "%", "the", "of", "and", "to"
        }
        crudos = re.findall(r"[a-z0-9]+", d)
        tokens = [t for t in crudos if t not in stop and len(t) >= 3]
        
        flags = {
            "tiene_ppa": bool(re.search(r"\b(ppp|ppa)\b", d)),
            "tiene_constantes": bool(re.search(r"\b(constante|constantes|constant)\b", d)),
            "tiene_corrientes": bool(re.search(r"\b(corriente|corrientes|current)\b", d)),
            "anio_base": None,
            "tiene_usd": bool(re.search(r"\b(us|usd|d[oó]lar|dolares|\$)\b", d)),
            "tiene_per_capita": bool(re.search(r"\bper\s+capita\b", d)),
        }
        
        m = re.search(r"\b(19|20)\d{2}\b", d)
        if m:
            flags["anio_base"] = m.group(0)
        
        return {"tokens": tokens, **flags}
    
    @staticmethod
    def _filtra_indicador(df: pd.DataFrame, col_ind: str, frase: str) -> pd.DataFrame:
        """
        Filtra el DataFrame para encontrar el indicador que coincida con la frase.
        
        Args:
            df: DataFrame con datos.
            col_ind: Nombre de la columna de indicador.
            frase: Frase a buscar.
        
        Returns:
            DataFrame filtrado.
        
        Raises:
            ValueError: Si no se extraen tokens válidos.
        """
        serie_norm = df[col_ind].astype(str).map(DataProcessor.normaliza_txt)
        t = DataProcessor._tokens_indicador(frase)
        tokens = t["tokens"]
        
        if not tokens:
            raise ValueError(
                "No se pudieron extraer tokens significativos de la descripción."
            )
        
        mask = pd.Series(True, index=serie_norm.index)
        for tok in tokens:
            rx = rf"\b{re.escape(tok)}\b" if re.search(r"[a-z]", tok) else re.escape(tok)
            mask &= serie_norm.str.contains(rx, regex=True, na=False)
        
        if t["tiene_per_capita"]:
            mask &= serie_norm.str.contains(r"\bper\s+capita\b", regex=True, na=False)
        if t["tiene_ppa"]:
            mask &= serie_norm.str.contains(r"\b(?:ppp|ppa)\b", regex=True, na=False)
        if t["tiene_constantes"] and not t["tiene_corrientes"]:
            mask &= serie_norm.str.contains(
                r"\b(?:constante|constantes|constant)\b", regex=True, na=False
            )
        elif t["tiene_corrientes"] and not t["tiene_constantes"]:
            mask &= serie_norm.str.contains(
                r"\b(?:corriente|corrientes|current)\b", regex=True, na=False
            )
        if t["anio_base"]:
            mask &= serie_norm.str.contains(fr"\b{t['anio_base']}\b", regex=True, na=False)
        if t["tiene_usd"]:
            mask &= serie_norm.str.contains(
                r"\b(?:us|usd|d[oó]lar|dolares|\$)\b", regex=True, na=False
            )
        
        candidatos = df[mask]
        
        if candidatos.empty:
            coincidencias = [
                sum(bool(re.search(rf"\b{re.escape(tok)}\b", s)) for tok in tokens)
                for s in serie_norm
            ]
            mask_relajado = pd.Series(
                coincidencias, index=serie_norm.index
            ) >= min(2, len(tokens))
            candidatos = df[mask_relajado]
        
        return candidatos
    
    def _procesar_archivo(self, path_excel: Path, frase: str) -> pd.DataFrame:
        """
        Procesa un archivo Excel individual.
        
        Args:
            path_excel: Ruta al archivo Excel.
            frase: Frase del indicador a buscar.
        
        Returns:
            DataFrame con la serie temporal del país.
        
        Raises:
            ValueError: Si no se encuentra el indicador o el formato es incorrecto.
        """
        hoja = self._elegir_hoja(path_excel)
        if hoja is None:
            raise ValueError("No hay hojas en el Excel.")
        
        header_row = self._autodetecta_header(path_excel, sheet_name=hoja, max_busqueda=10)
        df = pd.read_excel(path_excel, sheet_name=hoja, header=header_row)
        
        col_ind = self._nombre_col_indicator(df.columns)
        df_fil = self._filtra_indicador(df, col_ind, frase)
        
        if df_fil.empty:
            raise ValueError(
                f"No se encontró un indicador que coincida con: '{frase}'. "
                f"Archivo: {path_excel.name}"
            )
        
        if df_fil.shape[1] < 26:
            raise ValueError(
                f"Este archivo no tiene suficientes columnas de años "
                f"(tiene {df_fil.shape[1]})."
            )
        
        # Primera col = indicador; últimas 25 = años
        df_fil = df_fil.iloc[:, [0] + list(range(-25, 0))]
        
        serie = df_fil.iloc[0, 1:]
        try:
            serie.index = serie.index.astype(int)
        except Exception:
            pass
        serie = pd.to_numeric(serie, errors="coerce")
        
        pais = path_excel.stem
        serie.name = pais
        return serie.to_frame()
    
    def construir_df_final(self, progress_callback=None) -> pd.DataFrame:
        """
        Construye el DataFrame final con datos de todos los países.
        
        Args:
            progress_callback: Función opcional para reportar progreso (archivo, estado).
        
        Returns:
            DataFrame con índice=años, columnas=países, valores=indicador.
        
        Raises:
            FileNotFoundError: Si no se encuentran archivos Excel.
            ValueError: Si no se puede construir el DataFrame.
        """
        archivos = sorted(
            list(self.carpeta_datos.glob("*.xls")) + 
            list(self.carpeta_datos.glob("*.xlsx"))
        )
        
        if not archivos:
            raise FileNotFoundError(
                f"No se encontraron .xls/.xlsx en: {self.carpeta_datos}"
            )
        
        self._archivos = archivos
        print(f"Archivos encontrados: {[f.name for f in archivos]}")
        
        df_final = None
        for idx, p in enumerate(archivos):
            try:
                df_pais = self._procesar_archivo(p, self.frase_buscada)
                df_final = df_pais if df_final is None else df_final.join(
                    df_pais, how="outer"
                )
                print(f"[OK] {p.name}")
                if progress_callback:
                    progress_callback(p.name, "OK", idx + 1, len(archivos))
            except Exception as e:
                print(f"[ERROR] {p.name}: {e}")
                if progress_callback:
                    progress_callback(p.name, f"ERROR: {e}", idx + 1, len(archivos))
        
        if df_final is None:
            raise ValueError(
                "No se pudo construir df_final. "
                "Revisa encabezados, columna de indicador y el matching con la frase."
            )
        
        df_final = df_final.sort_index()
        df_final.index = df_final.index.astype(int)
        
        return df_final
    
    @staticmethod
    def prepara_datos(df: pd.DataFrame) -> pd.DataFrame:
        """
        Prepara los datos para animación (rellena NaN con 0).
        
        Args:
            df: DataFrame a preparar.
        
        Returns:
            DataFrame preparado.
        """
        return df.copy().fillna(0).astype(float)




if __name__ == "__main__":
    pass
