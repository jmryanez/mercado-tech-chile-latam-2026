#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/generar_descargas.py
Generador reproducible de datasets de descarga, explorador JSON y paquete Kaggle.
Segunda ronda de correcciones (v1.7.0).
Elimina cifras escritas a mano, error_est y descripciones inconsistentes.
"""

from __future__ import annotations
import json
import shutil
import zipfile
from pathlib import Path
import pandas as pd
import numpy as np
import celdas_vacias
from formato_dinero import numero, redondear
import re
from politica_publicacion import N_MIN_ESTADISTICOS, agregar_motivos, volcar_json, SEP_URLS, URL_DSS, URL_GOB, URL_SO, cita_texto, escribir_csv_publico, hacer_publicable

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "03_Fase_Procesar_Process" / "datos_limpios_processed"
RES_DIR = BASE_DIR / "04_Fase_Analizar_Analyze" / "resumenes"
DESC_DIR = BASE_DIR / "descargas"
DESC_DIR.mkdir(parents=True, exist_ok=True)
CIFRAS = json.loads((RES_DIR / "cifras_oficiales.json").read_text(encoding="utf-8"))


def descripcion_kaggle(version: str) -> str:
    """Descripción del dataset de Kaggle con la versión vigente del estudio (decisión D1): el renglón de la versión lo
    escribe este script, no se teclea, y el archivo queda igual al texto que se copia a la página."""
    ruta = BASE_DIR / "scripts" / "kaggle_descripcion_dataset.md"
    texto, n = re.subn(r"^Versión del estudio: \d+\.\d+\.\d+\.$", f"Versión del estudio: {version}.",
                       ruta.read_text(encoding="utf-8"), flags=re.M)
    if n != 1:
        raise RuntimeError(f"{ruta.name}: debe tener un renglón «Versión del estudio: X.Y.Z.» y tiene {n}")
    ruta.write_text(texto, encoding="utf-8")
    return texto


def _c(clave: str, campo: str = "str"):
    return CIFRAS[clave][campo]


def _miles(n) -> str:
    return numero(n, 0)

FLAGS = {
    "Brasil": "🇧🇷", "Argentina": "🇦🇷", "México": "🇲🇽", "Colombia": "🇨🇴",
    "Chile": "🇨🇱", "Perú": "🇵🇪", "Uruguay": "🇺🇾", "Costa Rica": "🇨🇷",
    "Ecuador": "🇪🇨", "Guatemala": "🇬🇹", "Bolivia": "🇧🇴",
    "República Dominicana": "🇩🇴", "Venezuela": "🇻🇪", "Panamá": "🇵🇦",
    "Paraguay": "🇵🇾", "El Salvador": "🇸🇻", "Honduras": "🇭🇳",
    "Nicaragua": "🇳🇮", "Cuba": "🇨🇺"
}


def bootstrap_median_ci(series: pd.Series, n_boot: int = 2000, seed: int = 20261116) -> tuple[float | None, float | None]:
    clean = series.dropna().values
    if len(clean) < 5:
        return None, None
    rng = np.random.default_rng(seed)
    boot_meds = [float(np.median(rng.choice(clean, size=len(clean), replace=True))) for _ in range(n_boot)]
    return redondear(float(np.percentile(boot_meds, 2.5)), 2), redondear(float(np.percentile(boot_meds, 97.5)), 2)


def generar_explorador_y_descargas():
    # 1. Cargar datasets limpios (solo fuentes no GOB; Get on Board se lee desde resúmenes públicos)
    so = pd.read_csv(CLEAN_DIR / "StackOverflow_LatAm_2024_20261111_v01_clean.csv")
    tlc = pd.read_csv(BASE_DIR / "descargas" / "Matriz_N30_19_Paises_LatAm.csv")
    
    # Cargar bandas salariales procesadas públicas
    b_cl = pd.read_csv(RES_DIR / "resumen_pub_bandas_chile_local.csv")
    b_rem = pd.read_csv(RES_DIR / "resumen_pub_bandas_remoto_sin_pais.csv")
    d_dss = pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_temporal.csv")
    
    # 1.A Get on Board: sus términos de la API pública no permiten publicar sus ofertas como dataset; aquí no se exporta
    # ninguna fila (solo agregados públicos en descargas y en el paquete de Kaggle). Reglas R41 y R51 del validador.
    

    # 1.B Stack Overflow LatAm CSV export
    escribir_csv_publico(so, DESC_DIR / "StackOverflow_LatAm_19_Paises_2024.csv", normalizar=False)  # datos fila a fila

    # 1.C Matriz de países (regla N ≥ 30)
    paises_matrix = []
    for _, r in tlc.iterrows():
        p_name = r["pais"]
        paises_matrix.append({
            "pais": p_name,
            "flag": FLAGS.get(p_name, "🌎"),
            "n_total": int(r["n_total"]),
            "n_sal": int(r["n_sal"]),
            "cumple_n30": bool(r["cumple_n30"]),
            "med_usd": redondear(float(r["med_usd"]), 1) if pd.notna(r["med_usd"]) else None,
            "p25_usd": redondear(float(r["p25_usd"]), 1) if pd.notna(r["p25_usd"]) else None,
            "p75_usd": redondear(float(r["p75_usd"]), 1) if pd.notna(r["p75_usd"]) else None,
            "iqr_usd": redondear(float(r["iqr_usd"]), 1) if pd.notna(r["iqr_usd"]) else None,
            "med_clp": int(redondear(r["med_clp"], 0)) if pd.notna(r["med_clp"]) else None,
            "ic95_mediana_inf_usd": redondear(float(r["ic95_mediana_inf_usd"]), 1) if pd.notna(r["ic95_mediana_inf_usd"]) else None,
            "ic95_mediana_sup_usd": redondear(float(r["ic95_mediana_sup_usd"]), 1) if pd.notna(r["ic95_mediana_sup_usd"]) else None,
            "tratamiento": str(r["tratamiento"]),
        })

    # 1.D Bandas Salariales y Saltos de Seniority (niveles agrupados y resúmenes públicos)
    salarios_saltos = []
    # Chile Local
    prev_med_cl = None
    for _, r in b_cl.iterrows():
        lvl = r["seniority_nivel"]
        n_val = int(r["n"])
        med_val = float(r["mediana_usd"]) if pd.notna(r.get("mediana_usd")) else None
        p25_val = float(r["p25_usd"]) if pd.notna(r.get("p25_usd")) else None
        p75_val = float(r["p75_usd"]) if pd.notna(r.get("p75_usd")) else None
        iqr_val = float(r["amplitud_p25_p75_usd"]) if pd.notna(r.get("amplitud_p25_p75_usd")) else (redondear(p75_val - p25_val, 1) if p25_val and p75_val else None)
        clp_val = float(r["mediana_clp_ref"]) if pd.notna(r.get("mediana_clp_ref")) else None
        salto_txt = "Base Inicial"
        if med_val is not None:
            if prev_med_cl is not None and prev_med_cl > 0:
                diff_pct = ((med_val - prev_med_cl) / prev_med_cl) * 100.0
                sign = "+" if diff_pct >= 0 else "−"
                salto_txt = f"{sign}{numero(abs(diff_pct), 1)}%"
            prev_med_cl = med_val
        else:  # ronda 23: un grupo sin mediana publicada no es la base de los saltos; la base es el primero con mediana
            salto_txt = f"Sin salto: N < {N_MIN_ESTADISTICOS} (solo se publica el N)"
        
        salarios_saltos.append({
            "ambito": "🇨🇱 Chile Local (Get on Board)",
            "alcance": "Chile Local",
            "nivel": lvl,
            "fuente": "Get on Board 2026",
            "n": n_val,
            "p25_usd": redondear(float(p25_val), 1) if p25_val is not None else None,
            "mediana_usd": redondear(float(med_val), 1) if med_val is not None else None,
            "p75_usd": redondear(float(p75_val), 1) if p75_val is not None else None,
            "iqr_usd": redondear(float(iqr_val), 1) if iqr_val is not None else None,
            "salto": salto_txt,
            "clp": int(redondear(clp_val, 0)) if clp_val is not None else None,
            "regla_n30": "✓ Válido (N ≥ 30)" if n_val >= 30 else "Exploratorio (N < 30)",
            "ic95_mediana_inf_usd": None,
            "ic95_mediana_sup_usd": None,
            "fuente_url": URL_GOB,
        })

    # Remoto sin país declarado
    prev_med_rem = None
    for _, r in b_rem.iterrows():
        lvl = r["seniority_nivel"]
        n_val = int(r["n"])
        med_val = float(r["mediana_usd"]) if pd.notna(r.get("mediana_usd")) else None
        p25_val = float(r["p25_usd"]) if pd.notna(r.get("p25_usd")) else None
        p75_val = float(r["p75_usd"]) if pd.notna(r.get("p75_usd")) else None
        iqr_val = float(r["amplitud_p25_p75_usd"]) if pd.notna(r.get("amplitud_p25_p75_usd")) else (redondear(p75_val - p25_val, 1) if p25_val and p75_val else None)
        clp_val = float(r["mediana_clp_ref"]) if pd.notna(r.get("mediana_clp_ref")) else None
        salto_txt = "Base Inicial"
        if med_val is not None:
            if prev_med_rem is not None and prev_med_rem > 0:
                diff_pct = ((med_val - prev_med_rem) / prev_med_rem) * 100.0
                sign = "+" if diff_pct >= 0 else "−"
                salto_txt = f"{sign}{numero(abs(diff_pct), 1)}%"
            prev_med_rem = med_val
        else:  # ronda 23: un grupo sin mediana publicada no es la base de los saltos; la base es el primero con mediana
            salto_txt = f"Sin salto: N < {N_MIN_ESTADISTICOS} (solo se publica el N)"
        
        salarios_saltos.append({
            "ambito": "🌎 Remoto sin país declarado (Get on Board)",
            "alcance": "Remoto sin país declarado",
            "nivel": lvl,
            "fuente": "Get on Board 2026",
            "n": n_val,
            "p25_usd": redondear(float(p25_val), 1) if p25_val is not None else None,
            "mediana_usd": redondear(float(med_val), 1) if med_val is not None else None,
            "p75_usd": redondear(float(p75_val), 1) if p75_val is not None else None,
            "iqr_usd": redondear(float(iqr_val), 1) if iqr_val is not None else None,
            "salto": salto_txt,
            "clp": int(redondear(clp_val, 0)) if clp_val is not None else None,
            "regla_n30": "✓ Válido (N ≥ 30)" if n_val >= 30 else "Exploratorio (N < 30)",
            "ic95_mediana_inf_usd": None,
            "ic95_mediana_sup_usd": None,
            "fuente_url": URL_GOB,
        })
    # Stack Overflow LatAm 2024
    so_sal = so[(so["salario_valido_flag"] == 1) | (so["salario_valido_flag"] == True)]
    tramos_order = [
        ("0-1 años (<2)", "0 a 1 años exp.", "Base Inicial"),
        ("2-4 años", "2 a 4 años exp.", None),
        ("5-9 años", "5 a 9 años exp.", None),
        ("10+ años", "10+ años exp.", None),
    ]
    prev_med_so = None
    for tramo_id, tramo_label, salto_txt in tramos_order:
        sub = so_sal[so_sal["tramo_experiencia"] == tramo_id]["salario_mensual_usd"]
        if len(sub) > 0:
            inf, sup = bootstrap_median_ci(sub)
            p25 = float(np.percentile(sub, 25))
            med = float(np.median(sub))
            p75 = float(np.percentile(sub, 75))
            if prev_med_so is not None and prev_med_so > 0:
                d = (med - prev_med_so) / prev_med_so * 100.0
                salto_txt = f"{'+' if d >= 0 else '−'}{numero(abs(d), 1)}%"
            prev_med_so = med
            salarios_saltos.append({
                "ambito": "🌎 América Latina (19 Países)",
                "alcance": "América Latina (19 Países)",
                "nivel": tramo_label,
                "fuente": "Stack Overflow LatAm 2024",
                "n": int(len(sub)),
                "p25_usd": redondear(float(p25), 1),
                "mediana_usd": redondear(float(med), 1),
                "p75_usd": redondear(float(p75), 1),
                "iqr_usd": redondear(float(p75 - p25), 1),
                "salto": salto_txt,
                "clp": int(redondear(med * float(_c("dolar_observado_bcch", "val")), 0)),
                "regla_n30": "✓ Válido (N ≥ 30)" if len(sub) >= 30 else "Exploratorio (N < 30)",
                "ic95_mediana_inf_usd": inf,
                "ic95_mediana_sup_usd": sup,
                "fuente_url": URL_SO,
            })

    # Data Science Salaries (residentes en EE.UU.)
    dss = pd.read_csv(CLEAN_DIR / "DataScienceSalaries_2020_2024_20261111_v01_clean.csv")
    dss_us = dss[dss["employee_residence"] == "United States"]
    exp_order = [
        ("EN", "Entry-level/Junior", "Base EE.UU."),
        ("MI", "Mid/Semi-Senior", None),
        ("SE", "Senior", None),
        ("EX", "Executive/Lead", None),
    ]
    prev_med = None
    for code, label, salto_txt in exp_order:
        sub = dss_us[dss_us["experience_level"] == code]["salario_mensual_usd"]
        if len(sub) > 0:
            inf, sup = bootstrap_median_ci(sub)
            p25 = float(np.percentile(sub, 25))
            med = float(np.median(sub))
            p75 = float(np.percentile(sub, 75))
            salto_real = salto_txt
            if prev_med is not None and prev_med > 0:
                diff_pct = ((med - prev_med) / prev_med) * 100.0
                sign = "+" if diff_pct >= 0 else "−"
                salto_real = f"{sign}{numero(abs(diff_pct), 1)}%"
            prev_med = med
            salarios_saltos.append({
                "ambito": "🇺🇸 Data Science Salaries, residentes en EE.UU.",
                "alcance": "Estados Unidos",
                "nivel": label,
                "fuente": "Data Science Salaries, residentes en EE.UU.",
                "n": int(len(sub)),
                "p25_usd": redondear(float(p25), 1),
                "mediana_usd": redondear(float(med), 1),
                "p75_usd": redondear(float(p75), 1),
                "iqr_usd": redondear(float(p75 - p25), 1),
                "salto": salto_real,
                "clp": int(redondear(med * float(_c("dolar_observado_bcch", "val")), 0)),
                "regla_n30": "✓ Válido (N ≥ 30)" if len(sub) >= 30 else "Exploratorio (N < 30)",
                "ic95_mediana_inf_usd": inf,
                "ic95_mediana_sup_usd": sup,
                "fuente_url": URL_DSS,
            })

    df_saltos = pd.DataFrame(salarios_saltos)
    df_saltos_pub = escribir_csv_publico(df_saltos, DESC_DIR / "Bandas_Salariales_y_Saltos_Seniority.csv")

    # 1.E Matriz de Validación de Integridad y Calidad
    n_so_sal_raw = int(so["salary_yearly_usd_raw"].notna().sum())
    pct_sin_salario = f"{numero(100 - float(_c('gob_pct_con_salario', 'val')), 1)}%"
    # Los 6 tipos de validación del Curso 5 (Módulo 4), con la misma regla y resultado que el documento 03
    validacion_matrix = [
        {
            "tipo": "1. Tipo de datos (Data type)",
            "fuentes_validadas": "Get on Board, Stack Overflow, Data Science Salaries e INE",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": "Salarios convertidos a numérico, fechas a AAAA-MM-DD (America/Santiago), identificadores a entero y banderas booleanas estrictas.",
            "poblacion": f"{_c('total_registros_crudos')} registros crudos",
            "excluidos": "0 errores de conversión",
            "resultado": "Tipos consistentes en las tablas limpias",
            "impacto": "Los cálculos agregados no dependen de conversiones silenciosas.",
        },
        {
            "tipo": "2. Rango de datos (Data range)",
            "fuentes_validadas": "Get on Board y Stack Overflow",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": f"Ventana de publicación 2026-01-01 a 2026-11-10; piso salarial propio de {_c('salario_min_filtro_usd')} USD mensuales en GOB; salarios anuales entre {_c('so_filtro_anual_min_usd')} y {_c('so_filtro_anual_max_usd')} USD en SO LatAm.",
            "poblacion": f"{_c('so_latam_total')} SO LatAm / {_c('gob_total_scope')} GOB",
            "excluidos": f"{_c('gob_salarios_anulados_txt')} salarios GOB bajo el piso anulados / {n_so_sal_raw - int(redondear(_c('so_latam_salarios_validos', 'val'), 0))} respuestas SO fuera del rango anual",
            "resultado": f"{_c('gob_salarios_validos')} salarios válidos GOB / {_c('so_latam_salarios_validos')} salarios válidos SO (de {_miles(n_so_sal_raw)})",
            "impacto": "Los valores imposibles no entran a las medianas.",
        },
        {
            "tipo": "3. Restricción de datos (Data constraints)",
            "fuentes_validadas": "Get on Board y Stack Overflow",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": "Claves únicas (job_id y ResponseId), categorías permitidas de modalidad y seniority, y exactamente los países LatAm definidos.",
            "poblacion": f"{_c('gob_total_scope')} vacantes / {_c('so_latam_total')} encuestados",
            "excluidos": "0 claves duplicadas",
            "resultado": "100% de registros dentro de las categorías permitidas",
            "impacto": "Cada oferta y cada encuestado se cuenta una sola vez.",
        },
        {
            "tipo": "4. Coherencia de datos (Data consistency)",
            "fuentes_validadas": "Get on Board y Stack Overflow",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": f"Salario mínimo ≤ salario máximo en cada oferta e integridad referencial de las tablas 1:N; tipo de cambio único de referencia: dólar observado BCCh de {_c('dolar_observado_bcch')} CLP/USD al 2026-11-10.",
            "poblacion": f"{_c('gob_salarios_validos')} vacantes con salario GOB",
            "excluidos": "0 inconsistencias lógicas",
            "resultado": "100% de claves foráneas válidas",
            "impacto": "Las tablas largas (tecnologías) se unen sin filas huérfanas.",
        },
        {
            "tipo": "5. Estructura de datos (Data structure)",
            "fuentes_validadas": "Get on Board y Stack Overflow",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": "Limpieza de etiquetas y entidades HTML, nombres de columna en snake_case y separación de multivalores en tablas largas 1:N.",
            "poblacion": f"{_c('gob_total_scope')} vacantes ({_c('gob_habilidades_rows')} filas 1:N) / {_c('so_latam_total')} encuestados ({_c('so_tecnologias_rows')} filas 1:N)",
            "excluidos": "0 etiquetas HTML en títulos",
            "resultado": "Tablas CSV UTF-8 limpias en formato ancho y largo",
            "impacto": "El salario se calcula por oferta o persona única, no por fila de tecnología.",
        },
        {
            "tipo": "6. Validación del código (Code validation)",
            "fuentes_validadas": "Get on Board y Stack Overflow",
            "ambito": "🇨🇱 Chile & 🌎 19 Países LatAm",
            "descripcion": "Revisión de lo que los formularios y la API de origen aceptaron sin validar: salarios bajo el piso en GOB y valores horarios o fuera de escala en SO.",
            "poblacion": f"{_c('so_latam_total')} SO LatAm / {_c('gob_total_scope')} GOB",
            "excluidos": f"{_c('so_latam_anulados_n')} salarios SO anulados",
            "resultado": "Salarios anulados sin borrar la fila (se mantiene para el conteo de tecnologías)",
            "impacto": "Las anomalías del origen quedan documentadas y fuera de las medianas.",
        },
    ]
    df_val = hacer_publicable(pd.DataFrame(validacion_matrix), es_mixta=True)
    df_val_pub = escribir_csv_publico(df_val, DESC_DIR / "Matriz_Validacion_Integridad_Calidad.csv")

    # 1.F Datasets complementarios
    df_q14 = pd.read_csv(RES_DIR / "resumen_q14_modalidad_x_seniority.csv")
    q14_list = df_q14.to_dict(orient="records")

    df_q15 = pd.read_csv(RES_DIR / "resumen_q15_tecnologia_x_seniority.csv")
    q15_list = df_q15.to_dict(orient="records")

    # Matriz de países completa
    matriz_tlc_list = tlc.to_dict(orient="records")

    def _registros(df_pub, originales=None):
        filas = df_pub.astype(object).where(df_pub.notna(), None).to_dict(orient="records")
        if originales:  # conserva los campos solo de presentación del sitio (p. ej. la bandera)
            for f, o in zip(filas, originales):
                for k, v in o.items():
                    f.setdefault(k, v)
        return filas

    # Estructura del Explorador Consolidado
    explorador_dict = {
        "paises_matrix": paises_matrix,
        # Regla R106 (ronda 23): las tablas del explorador son las filas publicadas (selladas, con fuente_url y los
        # mismos valores que el CSV de descargas/), no la lista previa al sellado: así la descarga del sitio es
        # idéntica al archivo publicado
        "salarios_saltos": _registros(df_saltos_pub, salarios_saltos),
        "validacion_matrix": _registros(df_val_pub),
        "matriz_n30": matriz_tlc_list,
        "q14_modalidad_x_seniority": q14_list,
        "q15_tecnologia_x_seniority": q15_list,
    }

    def clean_nans(obj):
        if obj is pd.NA:
            return None
        if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
            return None
        elif isinstance(obj, dict):
            return {k: clean_nans(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [clean_nans(v) for v in obj]
        return obj

    explorador_dict = clean_nans(explorador_dict)
    # Regla R96 (ronda 22): cada valor vacío lleva su motivo (N < 15 en Get on Board, N < 30 en intervalos), para que el
    # sitio no lo muestre como $0 ni con un motivo inventado
    agregar_motivos(explorador_dict["paises_matrix"], "n_sal", False)
    agregar_motivos(explorador_dict["salarios_saltos"], "n", lambda f: "get on board" in str(f.get("fuente", "")).lower())
    agregar_motivos(explorador_dict["q14_modalidad_x_seniority"], "n", True)
    agregar_motivos(explorador_dict["q15_tecnologia_x_seniority"], "n_senior_lead", True)

    # Guardar en raíz y en descargas (idénticos)
    with open(BASE_DIR / "explorador_datasets.json", "w", encoding="utf-8") as f:
        volcar_json(explorador_dict, f)
    with open(DESC_DIR / "Explorador_Datasets_Consolidados.json", "w", encoding="utf-8") as f:
        volcar_json(explorador_dict, f)

    # 1.G Empaquetar Datos_Limpios_Completos_GitHub.zip (solo para GitHub; no es un dataset de Kaggle)
    zip_path = DESC_DIR / "Datos_Limpios_Completos_GitHub.zip"
    from politica_publicacion import texto_licencias
    _licencias = texto_licencias(_c("meta_version"))
    (DESC_DIR / "LEEME_Licencias.txt").write_text(_licencias, encoding="utf-8")
    # Ronda 25 (corrección 5 de la revisión del plan): DATA_LICENSES.md también sale del registro único de fuentes
    from politica_publicacion import texto_data_licenses
    (BASE_DIR / "DATA_LICENSES.md").write_text(texto_data_licenses(_c("meta_version"), {
        "archivo": _c("gob_crudo_archivo"), "sha256": _c("gob_crudo_sha256"), "ofertas": _c("gob_total_raw"),
        "categorias": _c("gob_categorias_n"), "dss_filas": _c("dss_total")}), encoding="utf-8")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname in [
            "StackOverflow_LatAm_2024_20261111_v01_clean.csv",
            "StackOverflow_Tecnologias_2024_20261111_v01_clean.csv",
            "DataScienceSalaries_2020_2024_20261111_v01_clean.csv",
            "INE_ESI_2025_ReferenciaNacional_20261111_v01_clean.csv",
        ]:
            zf.write(CLEAN_DIR / fname, arcname=fname)
        zf.write(DESC_DIR / "Matriz_N30_19_Paises_LatAm.csv", arcname="Matriz_N30_19_Paises_LatAm.csv")
        zf.write(RES_DIR / "resumen_ic_diferencias.csv", arcname="resumen_ic_diferencias.csv")
        # Ronda 24: las licencias viajan con los datos (ODbL exige avisarla junto a los derivados)
        zf.writestr("LEEME_Licencias.txt", _licencias)

    # 1.G-bis Celdas vacías de los archivos de GitHub: se comprueban contra scripts/celdas_vacias.json y se explican
    # en descargas/LEEME_Celdas_Vacias.md (el mismo registro explica el Excel de Tableau y las columnas de Kaggle)
    reg_vac = celdas_vacias.cargar()
    for f in sorted(DESC_DIR.glob("*.csv")):
        celdas_vacias.comprobar(pd.read_csv(f), reg_vac["archivos"].get(f.name, {}), f.name)
    with zipfile.ZipFile(zip_path) as zf:
        for n in zf.namelist():
            if n.endswith(".csv"):
                with zf.open(n) as fh:
                    celdas_vacias.comprobar(pd.read_csv(fh), reg_vac["archivos"].get(n, {}), f"{zip_path.name}/{n}")
    (DESC_DIR / "LEEME_Celdas_Vacias.md").write_text(celdas_vacias.guia_markdown(reg_vac), encoding="utf-8")

    # 1.H Paquete para Kaggle con agregados de Get on Board (R22)
    generar_paquete_kaggle()

    print("Descargas y explorador_datasets.json generados con éxito.")


def generar_paquete_kaggle():
    """Genera de forma reproducible el paquete de datos para Kaggle en descargas/kaggle_dataset/."""
    kaggle_dir = DESC_DIR / "kaggle_dataset"
    shutil.rmtree(kaggle_dir, ignore_errors=True)
    kaggle_dir.mkdir(parents=True, exist_ok=True)

    # 1. Copias exactas de los 5 CSV limpios permitidos
    clean_files = [
        "StackOverflow_LatAm_2024_20261111_v01_clean.csv",
        "StackOverflow_Tecnologias_2024_20261111_v01_clean.csv",
        "DataScienceSalaries_2020_2024_20261111_v01_clean.csv",
        "INE_ESI_2025_ReferenciaNacional_20261111_v01_clean.csv",
        "Matriz_N30_19_Paises_LatAm.csv"
    ]
    for cf in clean_files:
        src = CLEAN_DIR / cf
        if not src.exists():
            src = DESC_DIR / cf
        shutil.copy2(src, kaggle_dir / cf)

    # 2. Agregados oficiales de Get on Board (sin PII, sin identificadores, N >= 5, sin min/max)
    # Ronda 25 (revisión de los cambios, menor 3): la descripción de cada archivo sale solo del diccionario
    # (scripts/diccionario_columnas_kaggle.json, clave «__archivo__»); aquí no se escribe un segundo texto.
    gob_files = [
        ("resumen_p1_tecnologias_gob_vs_so.csv", "gob_agregado_tecnologias.csv"),
        ("resumen_pub_bandas_chile_local.csv", "gob_agregado_bandas_chile_local.csv"),
        ("resumen_pub_bandas_remoto_sin_pais.csv", "gob_agregado_bandas_remoto_sin_pais.csv"),
        ("resumen_q12_modalidad_composicion_seniority.csv", "gob_agregado_modalidad.csv"),
        ("resumen_p3_salarios_modalidad_vs_ine.csv", "gob_agregado_modalidad_vs_ine.csv"),
        ("resumen_pub_ic_diferencias.csv", "gob_agregado_ic_diferencias.csv"),
        ("sql_q01_control_integridad_left_join.csv", "gob_agregado_control_integridad.csv")
    ]


    for src_name, dst_name in gob_files:
        df = pd.read_csv(RES_DIR / src_name)
        # Eliminar columnas de mínimo y máximo, y medias si es bandas salariales
        drop_cols = [c for c in df.columns if c.lower() in {"min_usd", "max_usd", "min_mensual_usd", "max_mensual_usd"}]
        if "bandas" in dst_name:
            drop_cols += [c for c in df.columns if c.lower() in {"media_usd", "media_clp_ref"}]
        if drop_cols:
            df = df.drop(columns=[c for c in drop_cols if c in df.columns])
        # Filtrar grupos con N < 5
        n_cols = [c for c in df.columns if c.lower() in {"n", "n_salarios_validos", "n_ofertas", "gob_n_ofertas", "n_total_salarios", "n_ofertas_con_salario_valido"}]
        for nc in n_cols:
            df = df[pd.to_numeric(df[nc], errors="coerce") >= 5]
        escribir_csv_publico(df, kaggle_dir / dst_name)

    # 3. dataset-metadata.json generado desde la lista real de archivos con descriptores y tipos
    dict_path = BASE_DIR / "scripts" / "diccionario_columnas_kaggle.json"
    if not dict_path.exists():
        raise FileNotFoundError(f"No existe el diccionario de columnas en {dict_path}")
    with open(dict_path, "r", encoding="utf-8") as f:
        col_dict = json.load(f)

    def map_dtype(dtype, serie=None) -> str:
        # una bandera True/False con celdas vacías (p. ej. «concluyente» sin IC) sigue siendo booleana, no texto
        if serie is not None and len(serie.dropna()) and set(serie.dropna().astype(str)) <= {"True", "False"}:
            return "boolean"
        d = str(dtype).lower()
        if "int" in d:
            return "integer"
        elif "float" in d or "double" in d:
            return "number"
        elif "bool" in d:
            return "boolean"
        elif "date" in d:
            return "datetime"
        return "string"

    reg_vac = celdas_vacias.cargar()["archivos"]
    resources = []
    for f in sorted(kaggle_dir.iterdir()):
        if f.is_file() and f.suffix == ".csv":
            if f.name not in col_dict:
                raise ValueError(f"Archivo {f.name} no se encuentra en {dict_path.name}")
            df_sample = pd.read_csv(f)
            vac_arch = reg_vac.get(f.name, {})
            celdas_vacias.comprobar(df_sample, vac_arch, f.name)
            if not str(col_dict[f.name].get("__archivo__", "")).strip():
                raise ValueError(f"{f.name}: falta su descripción («__archivo__») en {dict_path.name}")
            desc_archivo = col_dict[f.name]["__archivo__"]
            fields = []
            for col in df_sample.columns:
                if col == "__archivo__":
                    continue
                if col not in col_dict[f.name]:
                    raise ValueError(f"Columna '{col}' de {f.name} no se encuentra en {dict_path.name}")
                desc_col = col_dict[f.name][col]
                if col == "fuente_url":  # la descripción nombra los enlaces que de verdad trae el archivo (regla R77)
                    _urls = sorted({u for v in df_sample[col].dropna().astype(str) for u in v.split(SEP_URLS)})
                    desc_col = ("Enlaces a las fuentes de los datos de cada fila (texto; si son varias, van separadas por « ; »): "
                                + " y ".join(_urls))  # R105: nada pegado a una URL (ni coma ni punto)
                if re.search(r"d[óo]lar observado", desc_col, re.I):  # ronda 25 (B1): cita al BCCh con su URL
                    desc_col = f"{desc_col} Tipo de cambio: {cita_texto('bcch')}."
                if col in vac_arch:  # la explicación de sus celdas vacías (scripts/celdas_vacias.json)
                    desc_col = f"{desc_col} {vac_arch[col]['texto']}"
                type_col = map_dtype(df_sample[col].dtype, df_sample[col])
                fields.append({
                    "name": col,
                    "description": desc_col,
                    "type": type_col
                })
            resources.append({
                "path": f.name,
                "description": desc_archivo,
                "schema": {
                    "fields": fields
                }
            })

    meta = {
        "title": "Mercado Tech Chile y LatAm 2024-2026",
        "id": "manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026",
        # Auditoría externa de la 1.21.1 (M3): una sola licencia ODbL/DbCL para todo el dataset relicenciaba también los
        # agregados de Get on Board y el CSV del INE, que no la tienen. «other» es «Other (specified in description)»: la
        # descripción dice la licencia de cada grupo de archivos (scripts/kaggle_descripcion_dataset.md).
        "licenses": [{"name": "other"}],
        # La misma descripción (Markdown) que muestra la página del dataset en Kaggle (regla R39 del validador)
        "description": descripcion_kaggle(_c("meta_version")),
        "resources": resources
    }

    with open(kaggle_dir / "dataset-metadata.json", "w", encoding="utf-8") as f:
        volcar_json(meta, f)

    # Procedencia que muestra la página de Kaggle (Provenance: Sources y Collection Methodology). La API de Kaggle no la
    # recibe: se escribe aquí desde el registro único de fuentes y se copia a la página; la regla R100 compara la
    # captura de la página con este archivo (ronda 22: la página atribuía Data Science Salaries a foorilla / CC0).
    # R108 (ronda 24): un solo productor de texto plano (renglon_texto), con la URL seguida de un espacio
    from politica_publicacion import CREDITO_FUENTE, renglon_texto, exigir_urls_seguras
    _det = {"so": "Stack Overflow Annual Developer Survey 2024", "dss": "Data Science Salaries 2024, de Sazidul Islam en Kaggle",
            "ine": "INE Chile, Encuesta Suplementaria de Ingresos 2025", "gob": "Get on Board, API pública",
            "bcch": "Banco Central de Chile, Dólar Observado"}
    _cred = {"gob": "solo como estadísticas agregadas", "dss": "con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0",
             "so": CREDITO_FUENTE["so"], "ine": CREDITO_FUENTE["ine"], "bcch": CREDITO_FUENTE["bcch"]}
    procedencia = {
        "fuentes": renglon_texto(set(_det), prefijo="", nombres=_det, creditos=_cred),
        "metodologia": ("Las ofertas de Get on Board se descargaron de su API pública con corte 2026-11-10; la encuesta de "
                        "Stack Overflow y la tabla del INE se descargaron de sus sitios oficiales, y Data Science Salaries, "
                        "del dataset de Sazidul Islam en Kaggle. Un pipeline reproducible en Python limpia los datos, "
                        "normaliza salarios a USD mensuales (dólar observado BCCh del 2026-11-10), elimina duplicados y "
                        "valores fuera de rango y marca los grupos con N < 30. De Get on Board solo se publican agregados "
                        "(grupos con N ≥ 5; los grupos con N < 15 publican solo su N; sin mínimos ni máximos). Código y registro de cambios: "
                        "https://github.com/jmryanez/mercado-tech-chile-latam-2026"),
    }
    for _k, _t in procedencia.items():
        exigir_urls_seguras(_t, f"procedencia de Kaggle ({_k})")
    with open(BASE_DIR / "scripts" / "kaggle_procedencia.json", "w", encoding="utf-8") as f:
        volcar_json(procedencia, f)

    print(f"Paquete para Kaggle generado con éxito en {kaggle_dir} ({len(resources)} archivos CSV + metadata).")


if __name__ == "__main__":
    generar_explorador_y_descargas()
