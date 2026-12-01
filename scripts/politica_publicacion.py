"""Política única de publicación de Get on Board (única fuente de la regla).

Aplica a TODO lo público: archivos en git, sitio web, README, descargas, explorador,
Excel de Tableau Public, archivo ZIP, documentos .docx, PDF ejecutivo, gráficos, cuaderno
y paquete de datos de Kaggle.

Reglas:
1. Niveles de seniority permitidos:
   - Total Get on Board y modalidades: «Junior + Trainee + Semi-Senior» y «Senior + Lead».
   - Chile Local (y modalidades Híbrido y Presencial): «Junior + Trainee», «Semi-Senior» y «Senior + Lead».
   - Remotas sin país declarado: «Junior + Trainee + Semi-Senior» y «Senior + Lead».
   - Tecnología × seniority: solo «Senior + Lead».
   - Categoría × seniority: no se publica.
   Nunca Trainee, Junior, Senior o Lead sueltos.
2. Grupos con N < 15: solo se publica el N, sin ninguna otra cifra. Ningún grupo de 1 a 4 ofertas.
3. Sin mínimos ni máximos de Get on Board.
4. Las tablas de bandas no llevan promedios de grupos.
5. Cada tabla pública lleva la columna `fuente_url` con la URL de la fuente de cada fila
   (Get on Board: https://www.getonbrd.com).
6. Tablas detalladas y cifras internas residen únicamente en 04_Fase_Analizar_Analyze/resumenes_internos/.
"""
from __future__ import annotations

import re
import numpy as np
import pandas as pd

SENIOR_LEAD = "Senior + Lead"
JUNIOR_TRAINEE = "Junior + Trainee"
SEMI_SENIOR = "Semi-Senior"
RESTO = "Junior + Trainee + Semi-Senior"
CHILE_LOCAL = "Chile Local"
N_MIN_ESTADISTICOS = 15
PREFIJOS_ESTADISTICOS = ("media", "mediana", "p25", "p75", "min", "max", "amplitud", "ic95")

URL_GOB = "https://www.getonbrd.com"
URL_SO = "https://survey.stackoverflow.co/"
URL_DSS = "https://ai-jobs.net/salaries/"
URL_INE = "https://www.ine.gob.cl/"

R49_MINMAX = re.compile(r"(^|_)(min|max|minimo|maximo)(_|$)", re.I)
R49_STATS = re.compile(r"^(mediana|median|p25|p75|amplitud|ic95|media|mean)", re.I)
R49_NCOLS = ("n", "n_salarios_validos", "n_total_salarios", "n_ofertas_con_salario_valido")
R49_MEDIA = re.compile(r"(^|_)(media|mean|avg|promedio)(_|$)")
N_MIN_CONTEO = 5
R49_COLS_GRUPO_OK = ("junior_trainee_semi_senior", "junior_trainee", "senior_lead", "semi_senior")


def nivel_publicable(seniority: str, alcance: str) -> str:
    """Chile Local: Junior + Trainee / Semi-Senior / Senior + Lead. Ofertas remotas: Junior + Trainee + Semi-Senior / Senior + Lead."""
    if seniority in ("Senior", "Lead"):
        return SENIOR_LEAD
    if alcance == CHILE_LOCAL or alcance in ("Híbrido", "Presencial"):
        return SEMI_SENIOR if seniority == "Semi-Senior" else JUNIOR_TRAINEE
    return RESTO


def nivel_publicable_2(seniority: str) -> str:
    """Total de Get on Board y modalidades: Junior + Trainee + Semi-Senior / Senior + Lead."""
    return SENIOR_LEAD if seniority in ("Senior", "Lead") else RESTO


def agregar_niveles(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "seniority_nivel" in out.columns and "alcance_geo" in out.columns:
        out["seniority_pub"] = [nivel_publicable(s, a) for s, a in zip(out["seniority_nivel"], out["alcance_geo"])]
    if "seniority_nivel" in out.columns:
        out["seniority_pub2"] = out["seniority_nivel"].map(nivel_publicable_2)
    return out


def suprimir_n_menor(df: pd.DataFrame, col_n: str = "n") -> pd.DataFrame:
    """Deja vacíos los estadísticos de sueldo de los grupos con N < N_MIN_ESTADISTICOS (solo se publica su N)."""
    out = df.copy()
    if col_n not in out.columns:
        for c in R49_NCOLS:
            if c in out.columns:
                col_n = c
                break
    if col_n not in out.columns:
        return out

    chicos = pd.to_numeric(out[col_n], errors="coerce") < N_MIN_ESTADISTICOS
    for c in out.columns:
        cl = str(c).lower()
        if cl.startswith(PREFIJOS_ESTADISTICOS):
            out[c] = out[c].where(~chicos)
    return out


def detectar_url_fuente(texto: str) -> str:
    t = str(texto).lower()
    if "get on board" in t or "gob" in t or "getonbrd" in t:
        return URL_GOB
    if "stack overflow" in t or "so latam" in t or "so chile" in t:
        return URL_SO
    if "data science" in t or "dss" in t or "ai-jobs" in t:
        return URL_DSS
    if "ine" in t or "esi" in t:
        return URL_INE
    return URL_GOB


def hacer_publicable(df: pd.DataFrame, es_mixta: bool = False, alcance: str | None = None) -> pd.DataFrame:
    """Deja publicable una tabla con datos de Get on Board:
    - agrupa los niveles si existen sueltos;
    - deja vacía toda cifra (salvo el N) de los grupos con N < 15;
    - en tablas solo de Get on Board, quita columnas de mínimo y máximo;
    - en tablas mixtas, deja vacías las celdas de mínimo y máximo de filas de Get on Board;
    - agrega fuente_url según la fuente de cada fila.
    """
    out = df.copy()
    cols = list(out.columns)

    # 1. Agrupar niveles en columnas de texto si hay seniority_nivel
    if "seniority_nivel" in cols:
        def _map_cl(s):
            if s in (SENIOR_LEAD, "Senior", "Lead"):
                return SENIOR_LEAD
            if s in (SEMI_SENIOR, "Semi-Senior"):
                return SEMI_SENIOR
            if s in (JUNIOR_TRAINEE, "Junior", "Trainee"):
                return JUNIOR_TRAINEE
            return str(s)

        def _map_gen(s):
            if s in (SENIOR_LEAD, "Senior", "Lead"):
                return SENIOR_LEAD
            if s in (RESTO, "Junior", "Trainee", "Semi-Senior", JUNIOR_TRAINEE, SEMI_SENIOR):
                return RESTO
            return str(s)

        def _map_row(r):
            s = r["seniority_nivel"]
            if pd.isna(s):
                return s  # celda vacía explicada en celdas_vacias.json; nunca el texto «nan»
            row_str = " ".join(str(r[c]) for c in r.index if c != "seniority_nivel").lower()
            es_cl = "chile local" in row_str or "híbrido" in row_str or "presencial" in row_str
            if alcance == CHILE_LOCAL or es_cl:
                return _map_cl(s)
            else:
                return _map_gen(s)

        out["seniority_nivel"] = out.apply(_map_row, axis=1)

    # 2. Mínimos y máximos
    minmax_cols = [c for c in cols if R49_MINMAX.search(str(c).strip().lower())]
    if minmax_cols:
        if not es_mixta:
            out = out.drop(columns=minmax_cols)
        else:
            # En tabla mixta, vaciar solo filas de Get on Board
            txt_cols = [c for c in cols if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
            for idx, r in out.iterrows():
                row_txt = " ".join(str(r[c]) for c in txt_cols).lower()
                if "get on board" in row_txt or "gob" in row_txt:
                    for mc in minmax_cols:
                        out.at[idx, mc] = np.nan

    # 2b. Promedios: en Get on Board no se publican (sumando y restando promedios de grupos que se solapan se deduce el
    # promedio de un grupo chico, p. ej. tecnología × Junior + Trainee + Semi-Senior con N = 11). Las medianas no suman.
    media_cols = [c for c in out.columns if R49_MEDIA.search(str(c).strip().lower())]
    if media_cols:
        if not es_mixta:
            out = out.drop(columns=media_cols)
        else:
            txt_cols = [c for c in out.columns if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
            for idx, r in out.iterrows():
                row_txt = " ".join(str(r[c]) for c in txt_cols).lower()
                if "get on board" in row_txt or re.search(r"\bgob\b", row_txt):
                    for mc in media_cols:
                        out.at[idx, mc] = np.nan

    # 2c. Conteos de ofertas por tecnología y segmento: una celda de 1 a 4 ofertas se publica vacía («< 5»), igual que su
    # porcentaje, y también la celda complementaria del otro alcance (si no, se deduce restando del total).
    pares = [("n_gob_chile_local", "pct_gob_chile_local"), ("n_gob_remoto", "pct_gob_remoto")]
    if all(c in out.columns for c, _ in pares):
        chico = lambda c: pd.to_numeric(out[c], errors="coerce").between(1, N_MIN_CONTEO - 1)
        alguno = chico("n_gob_chile_local") | chico("n_gob_remoto")
        for c, pc in pares:
            out[c] = out[c].where(~alguno)
            if pc in out.columns:
                out[pc] = out[pc].where(~alguno)
    for c, pc in (("gob_n_ofertas", "pct_demanda_gob_total"),):
        if c in out.columns:
            m = pd.to_numeric(out[c], errors="coerce").between(1, N_MIN_CONTEO - 1)
            out[c] = out[c].where(~m)
            if pc in out.columns:
                out[pc] = out[pc].where(~m)
            for c2, pc2 in pares:
                if c2 in out.columns:
                    out[c2] = out[c2].where(~m)
                    if pc2 in out.columns:
                        out[pc2] = out[pc2].where(~m)

    # 3. Suprimir cifras con N < 15 y descartar grupos de 1 a 4
    col_n = next((c for c in cols if str(c).strip().lower() in R49_NCOLS), None)
    if col_n is not None:
        if not es_mixta:
            n_vals = pd.to_numeric(out[col_n], errors="coerce")
            out = out[~((n_vals >= 1) & (n_vals <= 4))].copy()
        conteo = lambda cl: cl in R49_NCOLS or cl.startswith(("n_", "total_", "cumple", "es_", "anio", "work_year")) or cl in ("n",)
        num_cols = [c for c in out.columns if not conteo(str(c).strip().lower()) and pd.api.types.is_numeric_dtype(out[c])]
        for c in num_cols:
            cl = str(c).strip().lower()
            grp = next((g for g in R49_COLS_GRUPO_OK if g in cl), None)
            nc = f"n_{grp}" if grp and f"n_{grp}" in out.columns else col_n
            n_comp = pd.to_numeric(out[nc], errors="coerce")
            chicos = n_comp < N_MIN_ESTADISTICOS
            if chicos.any():
                out[c] = out[c].where(~chicos)

    # 4. Agregar fuente_url
    if "fuente_url" not in out.columns:
        if not es_mixta:
            out["fuente_url"] = URL_GOB
        else:
            txt_cols = [c for c in cols if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
            urls = []
            for _, r in out.iterrows():
                row_txt = " ".join(str(r[c]) for c in txt_cols)
                urls.append(detectar_url_fuente(row_txt))
            out["fuente_url"] = urls

    return out
