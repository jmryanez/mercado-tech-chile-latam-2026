"""
Fase 4: Analizar (Analyze) — Ejecución Relacional SQLite + Análisis Descriptivo en Python
Certificado Profesional de Análisis de Datos de Google • Cursos 5, 7 y 8 (Caso Práctico)

Métodos aplicados:
- SQL: Ejecución de '04_consultas_analisis.sql' en SQLite en memoria
- Python: pandas y numpy para estadísticas no paramétricas, intervalos de confianza bootstrap al 95%,
  estratificación por seniority, análisis de sensibilidades y generación de la fuente única de cifras.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from politica_publicacion import (  # noqa: E402
    volcar_json,
    N_MIN_CONTEO,
    N_MIN_INFERENCIA,
    motivo_vacio,
    CHILE_LOCAL,
    SEMI_SENIOR,
    SENIOR_LEAD,
    JUNIOR_TRAINEE,
    RESTO,
    agregar_niveles,
    suprimir_n_menor,
    hacer_publicable,
    escribir_csv_publico,
    R49_COLS_GRUPO_OK,
    URL_GOB,
    URL_SO,
    URL_DSS,
)
from formato_dinero import dinero, numero, redondear  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CLEAN_DIR = BASE_DIR / "03_Fase_Procesar_Process" / "datos_limpios_processed"
SQL_FILE = BASE_DIR / "04_Fase_Analizar_Analyze" / "sql" / "04_consultas_analisis.sql"
RES_DIR = BASE_DIR / "04_Fase_Analizar_Analyze" / "resumenes"
RES_DIR.mkdir(parents=True, exist_ok=True)
RES_INT_DIR = BASE_DIR / "04_Fase_Analizar_Analyze" / "resumenes_internos"
RES_INT_DIR.mkdir(parents=True, exist_ok=True)
DOLAR_OBSERVADO_BCCH = 969.80

NOTA_FIJA_ALCANCE = (
    "Nota metodológica: modalidad y alcance son la misma partición: "
    "Chile Local = Híbrido + Presencial; Remoto sin país declarado = Remoto Local + Remoto Total."
)


def q25(s: pd.Series) -> float:
    return float(s.quantile(0.25))


def q75(s: pd.Series) -> float:
    return float(s.quantile(0.75))


def resumen_salarios(
    df: pd.DataFrame,
    group_col: str | list[str],
    col_usd: str = "salario_mensual_usd",
    col_clp: str = "salario_mensual_clp_ref",
) -> pd.DataFrame:
    """Calcula estadísticos descriptivos (N, media, mediana, p25/p75, amplitud IQR, min, max)."""
    agg = (
        df.groupby(group_col, dropna=False)[col_usd]
        .agg(
            n="count",
            media_usd="mean",
            mediana_usd="median",
            p25_usd=q25,
            p75_usd=q75,
            min_usd="min",
            max_usd="max",
        )
        .reset_index()
    )
    out = agg.copy()
    for c in ["media_usd", "mediana_usd", "p25_usd", "p75_usd", "min_usd", "max_usd"]:
        out[c] = redondear(out[c], 2)
    out["amplitud_p25_p75_usd"] = redondear((out["p75_usd"] - out["p25_usd"]), 2)
    # pesos desde la mediana sin redondear (redondear dos veces daba montos distintos en el sitio y en el Excel)
    out["mediana_clp_ref"] = redondear((agg["mediana_usd"] * DOLAR_OBSERVADO_BCCH), 0).astype(int)
    out["media_clp_ref"] = redondear((agg["media_usd"] * DOLAR_OBSERVADO_BCCH), 0).astype(int)
    out["cumple_n30"] = out["n"] >= 30
    return out


def diff_median_ci(s1: pd.Series | np.ndarray, s2: pd.Series | np.ndarray, n_boot: int = 10000, seed: int = 20261116) -> tuple[float, float, float, bool]:
    """Calcula la diferencia observada de medianas y el IC 95% bootstrap."""
    rng = np.random.default_rng(seed)
    a1 = np.asarray(pd.Series(s1).dropna())
    a2 = np.asarray(pd.Series(s2).dropna())
    if len(a1) == 0 or len(a2) == 0:
        return 0.0, 0.0, 0.0, False
    b1 = rng.choice(a1, size=(n_boot, len(a1)), replace=True)
    b2 = rng.choice(a2, size=(n_boot, len(a2)), replace=True)
    m1 = np.median(b1, axis=1)
    m2 = np.median(b2, axis=1)
    diffs = m1 - m2
    ci_low = redondear(float(np.percentile(diffs, 2.5)), 2)
    ci_high = redondear(float(np.percentile(diffs, 97.5)), 2)
    obs_diff = redondear(float(np.median(a1) - np.median(a2)), 2)
    concluyente = bool(not (ci_low <= 0 <= ci_high))
    return obs_diff, ci_low, ci_high, concluyente


def ejecutar_sql_oficial(
    vac: pd.DataFrame,
    hab: pd.DataFrame,
    so: pd.DataFrame,
    so_tech: pd.DataFrame,
    dss: pd.DataFrame,
    ine: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Carga tablas limpias en SQLite en memoria y ejecuta todas las consultas de 04_consultas_analisis.sql."""
    conn = sqlite3.connect(":memory:")
    vac.to_sql("vacantes", conn, index=False)
    hab.to_sql("vacante_habilidades", conn, index=False)
    so.to_sql("so_encuestados", conn, index=False)
    so_tech.to_sql("so_tecnologias", conn, index=False)
    dss.to_sql("dss_salarios", conn, index=False)
    ine.to_sql("ine_esi_2025", conn, index=False)

    sql_text = SQL_FILE.read_text(encoding="utf-8")
    pattern = re.compile(r"-- \[(SQL_SETUP|QUERY:\s*([a-zA-Z0-9_]+))\]\s*\n(.*?;)", re.DOTALL)
    resultados_sql: dict[str, pd.DataFrame] = {}
    consultas_gob = {
        "q01_control_integridad_left_join",
        "q02_tecnologias_cruce_demanda_vs_adopcion",
        "q03_gob_tecnologias_meta_20pct_having",
        "q04_gob_salarios_por_seniority",
        "q06_gob_salarios_por_modalidad_y_alcance",
        "q11a_gob_tecnologia_vs_salario",
        "q12_gob_modalidad_composicion_seniority",
        "q13_gob_salarios_por_categoria",
        "q14_gob_salarios_estratificados_seniority_alcance",
        "q14b_gob_salarios_estratificados_seniority_modalidad",
        "q15_gob_tecnologia_estratificada_seniority",
    }

    for kind, qname, stmt in pattern.findall(sql_text):
        if kind == "SQL_SETUP":
            conn.executescript(stmt)
        else:
            df_q = pd.read_sql_query(stmt, conn)
            resultados_sql[qname] = df_q
            df_q.to_csv(RES_INT_DIR / f"sql_{qname}.csv", index=False, encoding="utf-8")
            if qname in consultas_gob:
                alc = CHILE_LOCAL if "chile" in qname else None
                # tablas con filas de Get on Board y de Stack Overflow: la fuente y las reglas se aplican fila a fila
                es_mix = qname in ("q02_tecnologias_cruce_demanda_vs_adopcion", "q01_control_integridad_left_join")
                df_pub = hacer_publicable(df_q, es_mixta=es_mix, alcance=alc)
                if qname in ("q14_gob_salarios_estratificados_seniority_alcance", "q14b_gob_salarios_estratificados_seniority_modalidad"):
                    # ronda 23: la media de Get on Board no se publica en estas tablas; se quita la columna en vez de
                    # publicarla vacía en todas las filas (una columna siempre vacía no informa nada y confunde)
                    df_pub = df_pub.drop(columns=["media_mensual_usd"], errors="ignore")

                escribir_csv_publico(df_pub, RES_DIR / f"sql_{qname}.csv")
            else:
                escribir_csv_publico(df_q, RES_DIR / f"sql_{qname}.csv")

    conn.close()
    return resultados_sql


def main() -> None:
    vac = pd.read_csv(CLEAN_DIR / "GetOnBoard_Vacantes_2026_20261111_v01_clean.csv")
    hab = pd.read_csv(CLEAN_DIR / "GetOnBoard_Habilidades_2026_20261111_v01_clean.csv")
    so = pd.read_csv(CLEAN_DIR / "StackOverflow_LatAm_2024_20261111_v01_clean.csv")
    so_tech = pd.read_csv(CLEAN_DIR / "StackOverflow_Tecnologias_2024_20261111_v01_clean.csv")
    dss = pd.read_csv(CLEAN_DIR / "DataScienceSalaries_2020_2024_20261111_v01_clean.csv")
    ine = pd.read_csv(CLEAN_DIR / "INE_ESI_2025_ReferenciaNacional_20261111_v01_clean.csv")

    sql_res = ejecutar_sql_oficial(vac, hab, so, so_tech, dss, ine)
    ine_mediana_clp = float(ine.loc[ine["indicador"].str.contains("Mediano"), "monto_clp_mensual"].iloc[0])
    ine_mediana_usd = float(ine.loc[ine["indicador"].str.contains("Mediano"), "monto_usd_ref_20261110"].iloc[0])
    ine_media_clp = float(ine.loc[ine["indicador"].str.contains("Medio"), "monto_clp_mensual"].iloc[0])
    ine_media_usd = redondear(ine_media_clp / DOLAR_OBSERVADO_BCCH, 2)

    # =========================================================================
    # 1. PREGUNTA 1: DEMANDA VS ADOPCIÓN TECNOLÓGICA
    # =========================================================================
    df_p1 = sql_res["q02_tecnologias_cruce_demanda_vs_adopcion"].copy()
    n_chile_local = int((vac["alcance_geo"] == "Chile Local").sum())
    n_remoto = int((vac["alcance_geo"] == "Remoto sin país declarado").sum())
    df_p1["pct_gob_chile_local"] = redondear((100.0 * df_p1["n_gob_chile_local"] / n_chile_local), 4)  # sin doble redondeo al mostrar con 1 decimal
    df_p1["pct_gob_remoto"] = redondear((100.0 * df_p1["n_gob_remoto"] / n_remoto), 4)  # sin doble redondeo al mostrar con 1 decimal
    p_cl = df_p1["pct_adopcion_chile"] / 100.0
    df_p1["moe95_pp_chile"] = redondear((1.96 * np.sqrt(p_cl * (1.0 - p_cl) / float(so['es_chile'].sum())) * 100.0), 1)
    p_lat = df_p1["pct_adopcion_latam"] / 100.0
    df_p1["moe95_pp_latam"] = redondear((1.96 * np.sqrt(p_lat * (1.0 - p_lat) / float(len(so))) * 100.0), 1)
    # IC 95% de Wilson para la adopción en Chile (auditoría externa, m6): con proporciones chicas y N=133 el margen de
    # Wald baja de 0 (Databricks 2,3% ± 2,5 pp); el gráfico 01 dibuja este intervalo, que es asimétrico y no sale de [0, 100].
    _z, _n_cl = 1.96, float(so["es_chile"].sum())
    _centro = (p_cl + _z ** 2 / (2 * _n_cl)) / (1 + _z ** 2 / _n_cl)
    _medio = _z * np.sqrt(p_cl * (1 - p_cl) / _n_cl + _z ** 2 / (4 * _n_cl ** 2)) / (1 + _z ** 2 / _n_cl)
    df_p1["ic95_wilson_inf_pct_chile"] = redondear((_centro - _medio) * 100.0, 1)
    df_p1["ic95_wilson_sup_pct_chile"] = redondear((_centro + _medio) * 100.0, 1)
    df_p1["n_so_chile_total"] = int(_n_cl)  # N del intervalo de Wilson: todos los encuestados de Chile (R115)
    df_p1.to_csv(RES_INT_DIR / "resumen_p1_tecnologias_gob_vs_so.csv", index=False, encoding="utf-8")
    df_p1_pub = hacer_publicable(df_p1, es_mixta=True)
    escribir_csv_publico(df_p1_pub, RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv")

    # =========================================================================
    # 2. PREGUNTA 2: BANDAS SALARIALES POR SENIORITY (CHILE LOCAL Y REMOTO)
    # =========================================================================
    gob_sal = vac[vac["salario_valido_flag"] == True].copy()
    so_sal = so[so["salario_valido_flag"] == True].copy()

    # Bandas Chile Local exclusivas (PASO 1.3)
    gob_sal_cl = gob_sal[gob_sal["alcance_geo"] == "Chile Local"].copy()
    p2_bandas_cl = resumen_salarios(gob_sal_cl, "seniority_nivel")
    p2_bandas_cl["fuente"] = "Get on Board 2026 (Chile Local)"
    p2_bandas_cl["nota"] = NOTA_FIJA_ALCANCE
    p2_bandas_cl.to_csv(RES_INT_DIR / "resumen_p2_bandas_chile_local.csv", index=False, encoding="utf-8")

    # Bandas Remoto sin país declarado (PASO 1.3)
    gob_sal_rem = gob_sal[gob_sal["alcance_geo"] == "Remoto sin país declarado"].copy()
    p2_bandas_rem = resumen_salarios(gob_sal_rem, "seniority_nivel")
    p2_bandas_rem["fuente"] = "Get on Board 2026 (Remoto sin país declarado)"
    p2_bandas_rem["nota"] = NOTA_FIJA_ALCANCE
    p2_bandas_rem.to_csv(RES_INT_DIR / "resumen_p2_bandas_remoto_sin_pais.csv", index=False, encoding="utf-8")

    # Resumen general de experiencia (incluyendo SO y DSS EE.UU.)
    p2_gob_tot = resumen_salarios(gob_sal, "seniority_nivel")
    p2_gob_tot["fuente"] = "Get on Board 2026 (Chile + remotas)"
    p2_so = resumen_salarios(so_sal[so_sal["tramo_experiencia"] != "Sin dato"], "tramo_experiencia")
    p2_so["fuente"] = "Stack Overflow LatAm 2024"

    dss_us = dss[dss["employee_residence"] == "United States"].copy()
    p2_dss_us = resumen_salarios(dss_us, "experiencia_es")
    p2_dss_us["fuente"] = "Data Science Salaries (residentes en EE.UU.)"

    df_p2_general = pd.concat([p2_gob_tot, p2_so, p2_dss_us], ignore_index=True)
    df_p2_general.to_csv(RES_INT_DIR / "resumen_p2_salarios_experiencia.csv", index=False, encoding="utf-8")

    # =========================================================================
    # 3. PREGUNTA 3: MODALIDADES Y COMPARACIÓN INE (SOLO CHILE LOCAL)
    # =========================================================================
    p3_gob_mod = resumen_salarios(gob_sal, "modalidad_grupo")
    p3_gob_mod["fuente"] = "Get on Board 2026 (Modalidad)"
    p3_gob_mod["nota"] = NOTA_FIJA_ALCANCE

    p3_gob_geo = resumen_salarios(gob_sal, "alcance_geo")
    p3_gob_geo["fuente"] = "Get on Board 2026 (Alcance)"
    p3_gob_geo["nota"] = NOTA_FIJA_ALCANCE

    # Comparación INE exclusivamente con medianas Chile Local de Get on Board (PASO 1.4)
    med_cl_senior_gob = float(p2_bandas_cl.loc[p2_bandas_cl["seniority_nivel"] == "Senior", "mediana_usd"].iloc[0])
    med_cl_semi_gob = float(p2_bandas_cl.loc[p2_bandas_cl["seniority_nivel"] == "Semi-Senior", "mediana_usd"].iloc[0])
    med_cl_tot_gob = float(gob_sal_cl["salario_mensual_usd"].median())

    df_ine_comp = pd.DataFrame([
        {
            "segmento_gob_chile_local": f"Total Chile Local (N={len(gob_sal_cl)})",
            "mediana_usd_gob": med_cl_tot_gob,
            "mediana_clp_ref_gob": int(redondear(med_cl_tot_gob * DOLAR_OBSERVADO_BCCH, 0)),
            "mediana_clp_ine_esi_2025": int(redondear(ine_mediana_clp, 0)),
            "ratio_vs_ine": redondear((med_cl_tot_gob * DOLAR_OBSERVADO_BCCH) / ine_mediana_clp, 2),
            "etiqueta_metodologica": "referencial: oferta publicada (bruto/líquido no informado) vs ingreso líquido mediano de todos los ocupados de Chile",
        },
        {
            "segmento_gob_chile_local": f"Semi-Senior Chile Local (N={int(p2_bandas_cl.loc[p2_bandas_cl['seniority_nivel'] == 'Semi-Senior', 'n'].iloc[0])})",
            "mediana_usd_gob": med_cl_semi_gob,
            "mediana_clp_ref_gob": int(redondear(med_cl_semi_gob * DOLAR_OBSERVADO_BCCH, 0)),
            "mediana_clp_ine_esi_2025": int(redondear(ine_mediana_clp, 0)),
            "ratio_vs_ine": redondear((med_cl_semi_gob * DOLAR_OBSERVADO_BCCH) / ine_mediana_clp, 2),
            "etiqueta_metodologica": "referencial: oferta publicada (bruto/líquido no informado) vs ingreso líquido mediano de todos los ocupados de Chile",
        },
        {
            "segmento_gob_chile_local": f"Senior Chile Local (N={int(p2_bandas_cl.loc[p2_bandas_cl['seniority_nivel'] == 'Senior', 'n'].iloc[0])})",
            "mediana_usd_gob": med_cl_senior_gob,
            "mediana_clp_ref_gob": int(redondear(med_cl_senior_gob * DOLAR_OBSERVADO_BCCH, 0)),
            "mediana_clp_ine_esi_2025": int(redondear(ine_mediana_clp, 0)),
            "ratio_vs_ine": redondear((med_cl_senior_gob * DOLAR_OBSERVADO_BCCH) / ine_mediana_clp, 2),
            "etiqueta_metodologica": "referencial: oferta publicada (bruto/líquido no informado) vs ingreso líquido mediano de todos los ocupados de Chile",
        },
    ])
    escribir_csv_publico(df_ine_comp, RES_DIR / "resumen_p3_comparacion_ine_chile_local.csv")

    # Resumen explícito P3 Modalidad vs INE (huérfano requerido)
    p3_gob_mod_df = p3_gob_mod.copy()
    p3_gob_mod_df.rename(columns={"modalidad_grupo": "segmento"}, inplace=True)
    p3_gob_geo_df = p3_gob_geo.copy()
    p3_gob_geo_df.rename(columns={"alcance_geo": "segmento"}, inplace=True)
    p3_so_mod = resumen_salarios(so_sal, "modalidad_grupo")
    p3_so_mod["fuente"] = "Stack Overflow LatAm 2024 (Modalidad)"
    p3_so_mod.rename(columns={"modalidad_grupo": "segmento"}, inplace=True)

    df_p3_modalidad_vs_ine = pd.concat([p3_gob_mod_df, p3_gob_geo_df, p3_so_mod], ignore_index=True)
    df_p3_modalidad_vs_ine["ratio_mediana_vs_ine_esi_2025"] = redondear((df_p3_modalidad_vs_ine["mediana_usd"] / ine_mediana_usd), 2)
    # La brecha se calcula desde el cociente sin redondear (redondear dos veces cambia el último decimal)
    df_p3_modalidad_vs_ine["brecha_pct_vs_ine_esi_2025"] = redondear(((df_p3_modalidad_vs_ine["mediana_usd"] / ine_mediana_usd - 1.0) * 100.0), 1)
    df_p3_modalidad_vs_ine = df_p3_modalidad_vs_ine.drop(columns=[c for c in ("min_usd", "max_usd") if c in df_p3_modalidad_vs_ine.columns])
    df_p3_modalidad_vs_ine = hacer_publicable(df_p3_modalidad_vs_ine, es_mixta=True)
    escribir_csv_publico(df_p3_modalidad_vs_ine, RES_DIR / "resumen_p3_salarios_modalidad_vs_ine.csv")

    # =========================================================================
    # 4. PREGUNTA 4: TAMAÑO DE EMPRESA Y DSS EE.UU. (PASO 1.5)
    # =========================================================================
    so_sal_org = so_sal[so_sal["org_size_grupo"] != "Sin dato / NS-NR"].copy()
    p4_so_org = resumen_salarios(so_sal_org, "org_size_grupo")
    p4_so_org["fuente"] = "Stack Overflow LatAm 2024"

    # DSS SOLO residentes en EE.UU.
    p4_dss_us_size = resumen_salarios(dss_us, "tamano_es")
    p4_dss_us_size["fuente"] = "Data Science Salaries, residentes en EE.UU. (Tamaño)"

    # Serie anual DSS EE.UU. con proporción Senior y 2024 rotulado (parcial)
    dss_us_years = []
    for yr, grp in dss_us.groupby("work_year"):
        n_yr = len(grp)
        med_yr = redondear(float(grp["salario_mensual_usd"].median()), 2)
        p25_yr = redondear(float(grp["salario_mensual_usd"].quantile(0.25)), 2)
        p75_yr = redondear(float(grp["salario_mensual_usd"].quantile(0.75)), 2)
        pct_sen = redondear(float((grp["experiencia_es"] == "Senior").mean() * 100.0), 1)
        rotulo_anio = f"{yr} (parcial)" if yr == 2024 else str(yr)
        dss_us_years.append({
            "work_year": yr,
            "anio_rotulo": rotulo_anio,
            "n": n_yr,
            "cumple_n30": n_yr >= 30,
            "mediana_usd": med_yr,
            "p25_usd": p25_yr,
            "p75_usd": p75_yr,
            "pct_senior": pct_sen,
            "fuente": "Data Science Salaries, residentes en EE.UU.",
        })
    df_dss_us_years = pd.DataFrame(dss_us_years)
    escribir_csv_publico(df_dss_us_years, RES_DIR / "resumen_p4_dss_eeuu_temporal.csv")

    # Matriz DSS EE.UU. Año x Tamaño (formato largo para Tableau y análisis)
    dss_us_anio_tam = (
        dss_us.groupby(["work_year", "tamano_es"])["salario_mensual_usd"]
        .agg(n="count", mediana_usd="median")
        .reset_index()
    )
    dss_us_anio_tam["mediana_usd"] = redondear(dss_us_anio_tam["mediana_usd"], 2)
    dss_us_anio_tam["cumple_n30"] = dss_us_anio_tam["n"] >= 30
    escribir_csv_publico(dss_us_anio_tam, RES_DIR / "resumen_p4_dss_eeuu_anio_tamano.csv")

    # Resumen explícito P4 Tamaño de empresa SO LatAm (huérfano requerido)
    p4_so_org_grupo = p4_so_org.copy()
    p4_so_org_grupo.rename(columns={"org_size_grupo": "segmento"}, inplace=True)
    p4_so_org_grupo["fuente"] = "Stack Overflow LatAm 2024 (Grupo)"

    so_sal_detail = so_sal[so_sal["org_size_detalle"].notna() & (~so_sal["org_size_detalle"].isin(["Sin dato", "I don’t know", "I don't know"]))].copy()
    p4_so_org_det = resumen_salarios(so_sal_detail, "org_size_detalle")
    p4_so_org_det.rename(columns={"org_size_detalle": "segmento"}, inplace=True)
    p4_so_org_det["fuente"] = "Stack Overflow LatAm 2024 (Detalle)"

    # Ronda 22: Data Science Salaries se usa solo con residentes en EE.UU. (tablas resumen_p4_dss_eeuu_*); esta tabla ya no
    # trae filas de todas las residencias, que contradecían ese alcance (sus medianas no son las del estudio).
    df_p4_tamano_temporal = pd.concat([p4_so_org_grupo, p4_so_org_det], ignore_index=True)
    escribir_csv_publico(df_p4_tamano_temporal, RES_DIR / "resumen_p4_tamano_empresa_so.csv")

    # =========================================================================
    # 5. MATRIZ N ≥ 30 DE 19 PAÍSES LATAM CON BOOTSTRAP 95% CI
    # =========================================================================
    def bootstrap_ci(vals, n_boot=10000, seed=20261116):
        if len(vals) < 30:
            return ("", "")
        rng = np.random.default_rng(seed)
        boots = np.empty(n_boot)
        n = len(vals)
        for i in range(n_boot):
            boots[i] = np.median(rng.choice(vals, size=n, replace=True))
        inf = float(np.percentile(boots, 2.5))
        sup = float(np.percentile(boots, 97.5))
        return (redondear(inf, 2), redondear(sup, 2))

    ISO3_MAP = {
        "Argentina": "ARG", "Bolivia": "BOL", "Brasil": "BRA", "Chile": "CHL",
        "Colombia": "COL", "Costa Rica": "CRI", "Cuba": "CUB", "Ecuador": "ECU",
        "El Salvador": "SLV", "Guatemala": "GTM", "Honduras": "HND", "México": "MEX",
        "Nicaragua": "NIC", "Panamá": "PAN", "Paraguay": "PRY", "Perú": "PER",
        "República Dominicana": "DOM", "Uruguay": "URY", "Venezuela": "VEN",
    }

    matriz_rows = []
    for p in so["pais"].value_counts().index:
        tot = int((so["pais"] == p).sum())
        sub_sal = so_sal[so_sal["pais"] == p]["salario_mensual_usd"].dropna().values
        n_sal = len(sub_sal)
        cumple = n_sal >= 30
        med = redondear(float(np.median(sub_sal)), 2) if n_sal > 0 else 0.0
        p25 = redondear(float(np.percentile(sub_sal, 25)), 2) if n_sal > 0 else 0.0
        p75 = redondear(float(np.percentile(sub_sal, 75)), 2) if n_sal > 0 else 0.0
        iqr = redondear(p75 - p25, 2)
        clp = int(redondear(float(np.median(sub_sal)) * DOLAR_OBSERVADO_BCCH, 0)) if n_sal > 0 else 0  # sin doble redondeo
        inf, sup = bootstrap_ci(sub_sal)
        trat = "Inferencia No Paramétrica Válida (N ≥ 30)" if cumple else "Muestra Exploratoria (N < 30)"
        matriz_rows.append({
            "pais": p,
            "iso3": ISO3_MAP.get(p, ""),
            "n_total": tot,
            "n_sal": n_sal,
            "cumple_n30": cumple,
            "med_usd": med,
            "p25_usd": p25,
            "p75_usd": p75,
            "iqr_usd": iqr,
            "med_clp": clp,
            "ic95_mediana_inf_usd": inf,
            "ic95_mediana_sup_usd": sup,
            "tratamiento": trat,
        })
    df_matriz = pd.DataFrame(matriz_rows).sort_values(["n_total", "n_sal", "pais"], ascending=[False, False, True], kind="stable").reset_index(drop=True)
    escribir_csv_publico(df_matriz, CLEAN_DIR / "Matriz_N30_19_Paises_LatAm.csv", fuentes={"so"})
    escribir_csv_publico(df_matriz, BASE_DIR / "descargas" / "Matriz_N30_19_Paises_LatAm.csv", fuentes={"so"})

    # Resumen explícito Países SO LatAm N ≥ 30 (huérfano requerido)
    so_paises_list = []
    for pais, grp in so_sal.groupby("pais"):
        if len(grp) >= 30:
            so_paises_list.append(resumen_salarios(grp, "pais"))
    if so_paises_list:
        df_paises_n30 = pd.concat(so_paises_list, ignore_index=True)
        df_paises_n30.sort_values(by="mediana_usd", ascending=False, inplace=True)
        escribir_csv_publico(df_paises_n30, RES_DIR / "resumen_paises_so_latam_n30.csv")

    # =========================================================================
    # 6. ANÁLISIS DE SENSIBILIDADES (PASO 1.6)
    # =========================================================================
    # (a) Demanda tecnológica con y sin el empleador que más ofertas publica (se calcula; su identificador no se publica)
    n_tot_vac = len(vac)
    empresa_top = vac["company_id"].value_counts().idxmax()
    n_sin_empresa_top = len(vac[vac["company_id"] != empresa_top])
    hab_vac = hab.merge(vac[["job_id", "company_id"]], on="job_id")

    sens_rows = []
    for tipo in ["Lenguaje", "Cloud", "Base de datos"]:
        for t in df_p1[df_p1["tipo_tecnologia"] == tipo]["tecnologia"].unique():
            n_tot_t = int(hab[hab["tecnologia"] == t]["job_id"].nunique())
            pct_tot_t = redondear(100.0 * n_tot_t / n_tot_vac, 2)

            n_sin_t = int(hab_vac[(hab_vac["tecnologia"] == t) & (hab_vac["company_id"] != empresa_top)]["job_id"].nunique())
            pct_sin_t = redondear(100.0 * n_sin_t / n_sin_empresa_top, 2)

            # (b) Adopción SO con denominador "respondió el bloque"
            col_block = "respondio_lenguaje" if tipo == "Lenguaje" else ("respondio_platform" if tipo == "Cloud" else "respondio_database")
            n_block_latam = int(so[col_block].sum())
            n_block_chile = int(so[so["es_chile"]][col_block].sum())

            n_so_latam = int(df_p1.loc[df_p1["tecnologia"] == t, "so_n_latam"].iloc[0]) if (df_p1["tecnologia"] == t).any() else 0
            n_so_chile = int(df_p1.loc[df_p1["tecnologia"] == t, "so_n_chile"].iloc[0]) if (df_p1["tecnologia"] == t).any() else 0

            pct_block_latam = redondear(100.0 * n_so_latam / n_block_latam, 2) if n_block_latam > 0 else 0.0
            pct_block_chile = redondear(100.0 * n_so_chile / n_block_chile, 2) if n_block_chile > 0 else 0.0

            sens_rows.append({
                "tipo_tecnologia": tipo,
                "tecnologia": t,
                "gob_n_ofertas": n_tot_t,
                "pct_demanda_gob_total": pct_tot_t,
                "gob_n_sin_empresa_top": n_sin_t,
                "pct_demanda_sin_empresa_top": pct_sin_t,
                "so_pct_adopcion_latam_muestra_total": redondear(100.0 * n_so_latam / len(so), 2),
                "so_pct_adopcion_latam_responde_bloque": pct_block_latam,
                "so_pct_adopcion_chile_muestra_total": redondear(100.0 * n_so_chile / int(so['es_chile'].sum()), 2),
                "so_pct_adopcion_chile_responde_bloque": pct_block_chile,
            })
    df_sens = pd.DataFrame(sens_rows)
    df_sens.to_csv(RES_INT_DIR / "resumen_sensibilidades.csv", index=False, encoding="utf-8")
    # Público: solo la sensibilidad de Stack Overflow al denominador. La demanda sin el empleador que más publica queda
    # interna: con cualquier porcentaje «sin esa empresa» se reconstruye cuántas ofertas publica en cada tecnología.
    df_sens_pub = df_sens.drop(columns=["gob_n_ofertas", "pct_demanda_gob_total", "gob_n_sin_empresa_top", "pct_demanda_sin_empresa_top"])
    df_sens_pub["fuente_url"] = URL_SO
    escribir_csv_publico(df_sens_pub, RES_DIR / "resumen_sensibilidades.csv")

    # (c) Medianas por país en SO solo con Employment = "Employed, full-time"
    so_ft = so_sal[so_sal["empleo_raw"] == "Employed, full-time"]
    med_ft_by_country = so_ft.groupby("pais")["salario_mensual_usd"].agg(n_ft="count", mediana_ft_usd="median").reset_index()
    med_ft_by_country["mediana_ft_usd"] = redondear(med_ft_by_country["mediana_ft_usd"], 2)
    escribir_csv_publico(med_ft_by_country, RES_DIR / "resumen_sensibilidad_so_full_time.csv")

    # =========================================================================
    # 7. IC DE DIFERENCIAS (PASO 1.7)
    # =========================================================================
    # Diferencias de medianas bootstrap 10.000 resamples (semilla 20261116)
    diff_rows = []

    # 1. Chile - Argentina
    chile_sal = so_sal[so_sal["pais"] == "Chile"]["salario_mensual_usd"]
    arg_sal = so_sal[so_sal["pais"] == "Argentina"]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(chile_sal, arg_sal)
    diff_rows.append({"comparacion": "Chile − Argentina (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    # 2. Chile - México
    mex_sal = so_sal[so_sal["pais"] == "México"]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(chile_sal, mex_sal)
    diff_rows.append({"comparacion": "Chile − México (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    # 3. Chile - Colombia
    col_sal = so_sal[so_sal["pais"] == "Colombia"]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(chile_sal, col_sal)
    diff_rows.append({"comparacion": "Chile − Colombia (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    # 4. Senior Remoto - Senior Chile Local
    sr_rem = gob_sal[(gob_sal["seniority_nivel"] == "Senior") & (gob_sal["alcance_geo"] == "Remoto sin país declarado")]["salario_mensual_usd"]
    sr_loc = gob_sal[(gob_sal["seniority_nivel"] == "Senior") & (gob_sal["alcance_geo"] == "Chile Local")]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(sr_rem, sr_loc)
    diff_rows.append({"comparacion": "Senior Remoto sin país − Senior Chile Local (GOB)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    # 5. Semi-Senior Remoto - Semi-Senior Chile Local
    ssr_rem = gob_sal[(gob_sal["seniority_nivel"] == "Semi-Senior") & (gob_sal["alcance_geo"] == "Remoto sin país declarado")]["salario_mensual_usd"]
    ssr_loc = gob_sal[(gob_sal["seniority_nivel"] == "Semi-Senior") & (gob_sal["alcance_geo"] == "Chile Local")]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(ssr_rem, ssr_loc)
    diff_rows.append({"comparacion": "Semi-Senior Remoto sin país − Semi-Senior Chile Local (GOB)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    # 6. Cada tecnología Cloud - SQL dentro de Senior
    m_hab_sal = hab.merge(gob_sal, on="job_id")
    sr_hab_sal = m_hab_sal[m_hab_sal["seniority_nivel"] == "Senior"]
    sql_sr = sr_hab_sal[sr_hab_sal["tecnologia"] == "SQL"]["salario_mensual_usd"]
    aws_sr = sr_hab_sal[sr_hab_sal["tecnologia"] == "AWS"]["salario_mensual_usd"]
    azu_sr = sr_hab_sal[sr_hab_sal["tecnologia"] == "Microsoft Azure"]["salario_mensual_usd"]
    gcp_sr = sr_hab_sal[sr_hab_sal["tecnologia"] == "Google Cloud"]["salario_mensual_usd"]

    for cname, cseries in [("AWS − SQL (Senior GOB)", aws_sr), ("Microsoft Azure − SQL (Senior GOB)", azu_sr), ("Google Cloud − SQL (Senior GOB)", gcp_sr)]:
        d, lo, hi, conc = diff_median_ci(cseries, sql_sr)
        diff_rows.append({"comparacion": cname, "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc})

    df_diff = pd.DataFrame(diff_rows)
    df_diff.to_csv(RES_INT_DIR / "resumen_ic_diferencias.csv", index=False, encoding="utf-8")

    # =========================================================================
    # 7B. CAPA DE PUBLICACIÓN (Kaggle y Tableau): niveles agrupados y N < 15 sin estadísticos
    # =========================================================================
    gob_pub = agregar_niveles(gob_sal)
    pub_cl = suprimir_n_menor(resumen_salarios(gob_pub[gob_pub["alcance_geo"] == CHILE_LOCAL], "seniority_pub")).rename(columns={"seniority_pub": "seniority_nivel"})
    pub_cl["fuente"] = "Get on Board 2026 (Chile Local)"
    pub_cl["nota"] = NOTA_FIJA_ALCANCE
    pub_cl_pub = hacer_publicable(pub_cl, alcance=CHILE_LOCAL)
    pub_cl_pub = pub_cl_pub.drop(columns=[c for c in ("media_usd", "media_clp_ref", "min_usd", "max_usd") if c in pub_cl_pub.columns])
    escribir_csv_publico(pub_cl_pub, RES_DIR / "resumen_pub_bandas_chile_local.csv", fuentes={"gob"})
    escribir_csv_publico(pub_cl_pub, RES_DIR / "resumen_p2_bandas_chile_local.csv", fuentes={"gob"})

    pub_rem = suprimir_n_menor(resumen_salarios(gob_pub[gob_pub["alcance_geo"] != CHILE_LOCAL], "seniority_pub")).rename(columns={"seniority_pub": "seniority_nivel"})
    pub_rem["fuente"] = "Get on Board 2026 (Remoto sin país declarado)"
    pub_rem["nota"] = NOTA_FIJA_ALCANCE
    pub_rem_pub = hacer_publicable(pub_rem)
    pub_rem_pub = pub_rem_pub.drop(columns=[c for c in ("media_usd", "media_clp_ref", "min_usd", "max_usd") if c in pub_rem_pub.columns])
    escribir_csv_publico(pub_rem_pub, RES_DIR / "resumen_pub_bandas_remoto_sin_pais.csv", fuentes={"gob"})
    escribir_csv_publico(pub_rem_pub, RES_DIR / "resumen_p2_bandas_remoto_sin_pais.csv", fuentes={"gob"})

    pub_tot = suprimir_n_menor(resumen_salarios(gob_pub, "seniority_pub2")).rename(columns={"seniority_pub2": "seniority_nivel"})
    pub_tot["fuente"] = "Get on Board 2026 (Chile + remotas)"
    pub_tot = hacer_publicable(pub_tot)
    escribir_csv_publico(pub_tot, RES_DIR / "resumen_pub_p2_gob_total.csv", fuentes={"gob"})

    df_p2_pub = pd.concat([pub_tot, p2_so, p2_dss_us], ignore_index=True)
    # Cada fila lleva el enlace de su propia fuente
    df_p2_pub["fuente_url"] = df_p2_pub["fuente"].map(lambda f: URL_GOB if "Get on Board" in str(f) else (URL_SO if "Stack Overflow" in str(f) else URL_DSS))
    df_p2_pub = hacer_publicable(df_p2_pub, es_mixta=True)
    escribir_csv_publico(df_p2_pub, RES_DIR / "resumen_p2_salarios_experiencia.csv")

    pub_ine = df_ine_comp.copy()
    _sl_cl = pub_cl.set_index("seniority_nivel").loc[SENIOR_LEAD]
    pub_ine.iloc[2, pub_ine.columns.get_loc("segmento_gob_chile_local")] = f"{SENIOR_LEAD} Chile Local (N={int(_sl_cl['n'])})"
    pub_ine.iloc[2, pub_ine.columns.get_loc("mediana_usd_gob")] = float(_sl_cl["mediana_usd"])
    pub_ine.iloc[2, pub_ine.columns.get_loc("mediana_clp_ref_gob")] = int(redondear(float(_sl_cl["mediana_usd"]) * DOLAR_OBSERVADO_BCCH, 0))
    pub_ine.iloc[2, pub_ine.columns.get_loc("ratio_vs_ine")] = redondear((float(_sl_cl["mediana_usd"]) * DOLAR_OBSERVADO_BCCH) / ine_mediana_clp, 2)
    pub_ine = hacer_publicable(pub_ine, es_mixta=True)
    escribir_csv_publico(pub_ine, RES_DIR / "resumen_pub_p3_comparacion_ine_chile_local.csv")
    escribir_csv_publico(pub_ine, RES_DIR / "resumen_p3_comparacion_ine_chile_local.csv")

    pub_rows = []
    # 1. Chile - Argentina
    d, lo, hi, conc = diff_median_ci(chile_sal, arg_sal)
    n_a, n_b = len(chile_sal), len(arg_sal)
    conc = conc if min(n_a, n_b) >= 30 else False
    etq = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc else "no concluyente")
    pub_rows.append({"comparacion": "Chile − Argentina (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq, "fuente_url": URL_SO})

    # 2. Chile - México
    d, lo, hi, conc = diff_median_ci(chile_sal, mex_sal)
    n_a, n_b = len(chile_sal), len(mex_sal)
    conc = conc if min(n_a, n_b) >= 30 else False
    etq = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc else "no concluyente")
    pub_rows.append({"comparacion": "Chile − México (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq, "fuente_url": URL_SO})

    # 3. Chile - Colombia
    d, lo, hi, conc = diff_median_ci(chile_sal, col_sal)
    n_a, n_b = len(chile_sal), len(col_sal)
    conc = conc if min(n_a, n_b) >= 30 else False
    etq = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc else "no concluyente")
    pub_rows.append({"comparacion": "Chile − Colombia (SO LatAm)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq, "fuente_url": URL_SO})

    # 4. Senior + Lead Remoto sin país − Senior + Lead Chile Local (GOB)
    _sl = gob_pub["seniority_pub2"] == SENIOR_LEAD
    s_rem_sl = gob_pub[_sl & (gob_pub["alcance_geo"] != CHILE_LOCAL)]["salario_mensual_usd"]
    s_loc_sl = gob_pub[_sl & (gob_pub["alcance_geo"] == CHILE_LOCAL)]["salario_mensual_usd"]
    d, lo, hi, conc = diff_median_ci(s_rem_sl, s_loc_sl)
    n_a, n_b = len(s_rem_sl), len(s_loc_sl)
    conc = conc if min(n_a, n_b) >= 30 else False
    etq = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc else "no concluyente")
    pub_rows.append({"comparacion": f"{SENIOR_LEAD} Remoto sin país − {SENIOR_LEAD} Chile Local (GOB)", "diferencia_observada_usd": d, "ic95_inf_usd": lo, "ic95_sup_usd": hi, "concluyente": conc, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq, "fuente_url": URL_GOB})
    pub_ic_sl = (d, lo, hi, conc)

    # 5. Cloud − sin Cloud (Senior + Lead GOB)
    _sl_jobs = gob_pub[_sl]
    cloud_jids = set(hab.loc[hab["tipo_tecnologia"] == "Cloud", "job_id"])
    _sl_cloud = _sl_jobs[_sl_jobs["job_id"].isin(cloud_jids)]["salario_mensual_usd"]
    _sl_no_cloud = _sl_jobs[~_sl_jobs["job_id"].isin(cloud_jids)]["salario_mensual_usd"]
    d_cloud, lo_cloud, hi_cloud, conc_cloud = diff_median_ci(_sl_cloud, _sl_no_cloud)
    n_a, n_b = len(_sl_cloud), len(_sl_no_cloud)
    conc_cloud = conc_cloud if min(n_a, n_b) >= 30 else False
    etq_cloud = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc_cloud else "no concluyente")
    pub_rows.append({"comparacion": f"Cloud − sin Cloud ({SENIOR_LEAD} GOB)", "diferencia_observada_usd": d_cloud, "ic95_inf_usd": lo_cloud, "ic95_sup_usd": hi_cloud, "concluyente": conc_cloud, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq_cloud, "fuente_url": URL_GOB})
    pub_ic_cloud = (d_cloud, lo_cloud, hi_cloud, conc_cloud)

    # 6..8 AWS, Azure, GCP vs SQL within Senior + Lead
    _hab_sl = hab.merge(gob_pub[_sl], on="job_id")
    _sql_sl = _hab_sl[_hab_sl["tecnologia"] == "SQL"]["salario_mensual_usd"]
    for _tec, _nom in [("AWS", "AWS"), ("Microsoft Azure", "Microsoft Azure"), ("Google Cloud", "Google Cloud")]:
        _tec_s = _hab_sl[_hab_sl["tecnologia"] == _tec]["salario_mensual_usd"]
        d2, lo2, hi2, conc2 = diff_median_ci(_tec_s, _sql_sl)
        n_a, n_b = len(_tec_s), len(_sql_sl)
        conc2 = conc2 if min(n_a, n_b) >= 30 else False
        etq2 = "exploratorio (N < 30)" if min(n_a, n_b) < 30 else ("concluyente" if conc2 else "no concluyente")
        pub_rows.append({"comparacion": f"{_nom} − SQL ({SENIOR_LEAD} GOB)", "diferencia_observada_usd": d2, "ic95_inf_usd": lo2, "ic95_sup_usd": hi2, "concluyente": conc2, "n_grupo_a": n_a, "n_grupo_b": n_b, "etiqueta": etq2, "fuente_url": URL_GOB})

    df_pub_diff = pd.DataFrame(pub_rows)
    # Método: bootstrap con remuestreo independiente de cada grupo (no pareado). En «tecnología − SQL» una misma oferta
    # puede pedir ambas tecnologías, así que los grupos no son independientes y el intervalo sería solo aproximado.
    df_pub_diff["metodo"] = df_pub_diff["comparacion"].map(
        lambda c: "Bootstrap independiente por grupo; los grupos comparten ofertas, intervalo aproximado"
        if "− SQL" in c else "Bootstrap independiente por grupo")
    # Ronda 25 (bloqueante B2 de la cuarta auditoría de cierre): la regla N ≥ 30 del estudio (la misma de la matriz de
    # países) vale para toda inferencia. Si algún grupo de la comparación tiene N < 30, se publica solo la diferencia
    # observada, como exploratoria: sin intervalo (ic95_* vacíos), sin lectura concluyente / no concluyente
    # (concluyente vacía) y con el motivo en «metodo». Los vacíos están explicados en scripts/celdas_vacias.json.
    _sin_ic = df_pub_diff[["n_grupo_a", "n_grupo_b"]].min(axis=1) < N_MIN_INFERENCIA
    df_pub_diff.loc[_sin_ic, ["ic95_inf_usd", "ic95_sup_usd"]] = np.nan
    df_pub_diff["concluyente"] = df_pub_diff["concluyente"].astype(object).where(~_sin_ic, None)
    # el motivo es el mismo de la matriz de países y del explorador (motivo_vacio): «No se calcula: N < 30»
    df_pub_diff.loc[_sin_ic, "metodo"] = motivo_vacio("ic95_inf_usd", df_pub_diff.loc[_sin_ic, ["n_grupo_a", "n_grupo_b"]].min(axis=1).min(), False)
    escribir_csv_publico(df_pub_diff, RES_DIR / "resumen_pub_ic_diferencias.csv")
    escribir_csv_publico(df_pub_diff, RES_DIR / "resumen_ic_diferencias.csv")

    # =========================================================================
    # 8. Q14 Y Q15 ESTRATIFICACIONES
    # =========================================================================
    g1 = gob_sal.groupby(["seniority_nivel", "alcance_geo"])["salario_mensual_usd"].agg(
        n="count", mediana_usd="median", p25_usd=q25, p75_usd=q75
    ).reset_index()
    g1["dimension"] = "alcance_geo"
    g1.rename(columns={"alcance_geo": "estrato"}, inplace=True)

    g2 = gob_sal.groupby(["seniority_nivel", "modalidad_grupo"])["salario_mensual_usd"].agg(
        n="count", mediana_usd="median", p25_usd=q25, p75_usd=q75
    ).reset_index()
    g2["dimension"] = "modalidad_grupo"
    g2.rename(columns={"modalidad_grupo": "estrato"}, inplace=True)

    df_q14 = pd.concat([g1, g2], ignore_index=True)
    df_q14["cumple_n30"] = df_q14["n"] >= 30
    df_q14["rotulo_metodologico"] = df_q14["cumple_n30"].apply(lambda x: "Inferencia válida (N ≥ 30)" if x else "Exploratorio (N < 30)")
    for c in ["mediana_usd", "p25_usd", "p75_usd"]:
        df_q14[c] = redondear(df_q14[c], 2)
    df_q14["nota"] = NOTA_FIJA_ALCANCE
    df_q14.to_csv(RES_INT_DIR / "resumen_q14_modalidad_x_seniority.csv", index=False, encoding="utf-8")

    g1_pub = gob_pub.groupby(["seniority_pub", "alcance_geo"])["salario_mensual_usd"].agg(
        n="count", mediana_usd="median", p25_usd=q25, p75_usd=q75
    ).reset_index().rename(columns={"seniority_pub": "seniority_nivel", "alcance_geo": "estrato"})
    g1_pub["dimension"] = "alcance_geo"

    g2_pub = gob_pub.groupby(["seniority_pub2", "modalidad_grupo"])["salario_mensual_usd"].agg(
        n="count", mediana_usd="median", p25_usd=q25, p75_usd=q75
    ).reset_index().rename(columns={"seniority_pub2": "seniority_nivel", "modalidad_grupo": "estrato"})
    g2_pub["dimension"] = "modalidad_grupo"

    df_q14_pub = pd.concat([g1_pub, g2_pub], ignore_index=True)
    df_q14_pub["cumple_n30"] = df_q14_pub["n"] >= 30
    df_q14_pub["rotulo_metodologico"] = df_q14_pub["cumple_n30"].apply(lambda x: "Inferencia válida (N ≥ 30)" if x else "Exploratorio (N < 30)")
    for c in ["mediana_usd", "p25_usd", "p75_usd"]:
        df_q14_pub[c] = redondear(df_q14_pub[c], 2)
    df_q14_pub["nota"] = NOTA_FIJA_ALCANCE
    df_q14_pub = hacer_publicable(df_q14_pub)
    escribir_csv_publico(df_q14_pub, RES_DIR / "resumen_q14_modalidad_x_seniority.csv", fuentes={"gob"})

    # Q15
    m_gob_tech = hab.merge(gob_sal, on="job_id")
    tech_counts = m_gob_tech.groupby("tecnologia")["job_id"].nunique()
    tech_n30_list = tech_counts[tech_counts >= 30].index.tolist()
    q15_rows = []
    for t in tech_n30_list:
        sub = m_gob_tech[m_gob_tech["tecnologia"] == t]
        n_tot = len(sub)
        sen_lead = (sub["seniority_nivel"].isin(["Senior", "Lead"])).sum()
        pct_sen_lead = redondear(sen_lead / n_tot * 100, 1)

        sub_sen = sub[sub["seniority_nivel"] == "Senior"]
        n_sen = len(sub_sen)
        med_sen = redondear(float(sub_sen["salario_mensual_usd"].median()), 2) if n_sen > 0 else None

        sub_semi = sub[sub["seniority_nivel"] == "Semi-Senior"]
        n_semi = len(sub_semi)
        med_semi = redondear(float(sub_semi["salario_mensual_usd"].median()), 2) if n_semi > 0 else None

        q15_rows.append({
            "tecnologia": t,
            "n_total_salarios": n_tot,
            "mediana_total_usd": redondear(float(sub["salario_mensual_usd"].median()), 2),
            "pct_senior_lead": pct_sen_lead,
            "n_senior": n_sen,
            "mediana_senior_usd": med_sen,
            "n_semi_senior": n_semi,
            "mediana_semi_senior_usd": med_semi,
        })
    df_q15 = pd.DataFrame(q15_rows).sort_values(by="pct_senior_lead", ascending=False)
    df_q15.to_csv(RES_INT_DIR / "resumen_q15_tecnologia_x_seniority.csv", index=False, encoding="utf-8")

    q15_pub_rows = []
    for t in tech_n30_list:
        sub = m_gob_tech[m_gob_tech["tecnologia"] == t]
        n_tot = len(sub)
        sub_sl = sub[sub["seniority_nivel"].isin(["Senior", "Lead"])]
        n_sl = len(sub_sl)
        pct_sl = redondear(n_sl / n_tot * 100, 1)
        med_sl = redondear(float(sub_sl["salario_mensual_usd"].median()), 2) if n_sl > 0 else None
        q15_pub_rows.append({
            "estado_senior_lead": "exploratorio (N < 30)" if n_sl < 30 else "válido (N ≥ 30)",
            "tecnologia": t,
            "n_total_salarios": n_tot,
            "mediana_total_usd": redondear(float(sub["salario_mensual_usd"].median()), 2),
            "pct_senior_lead": pct_sl,
            "n_senior_lead": n_sl,
            "mediana_senior_lead_usd": med_sl,
        })
    df_q15_pub = pd.DataFrame(q15_pub_rows).sort_values(by="pct_senior_lead", ascending=False)
    df_q15_pub = hacer_publicable(df_q15_pub)
    escribir_csv_publico(df_q15_pub, RES_DIR / "resumen_q15_tecnologia_x_seniority.csv", fuentes={"gob"})

    # Q11 y Q12
    gob_tech_m = pd.merge(gob_sal, hab, on="job_id", how="inner")
    q11_gob_py = resumen_salarios(gob_tech_m, ["tipo_tecnologia", "tecnologia"])
    q11_gob_py = q11_gob_py[q11_gob_py["n"] >= 30].copy()
    q11_gob_py = pd.merge(
        q11_gob_py,
        df_p1[["tipo_tecnologia", "tecnologia", "gob_n_ofertas", "pct_demanda_gob_total"]],
        on=["tipo_tecnologia", "tecnologia"],
        how="left",
    ).sort_values(["tipo_tecnologia", "mediana_usd"], ascending=[True, False])
    q11_gob_py["fuente"] = "Get on Board 2026"

    so_tech_m = pd.merge(so_sal, so_tech[["ResponseId", "tipo_tecnologia", "tecnologia"]], on="ResponseId", how="inner")
    gob_techs_n30 = set(zip(q11_gob_py["tipo_tecnologia"], q11_gob_py["tecnologia"])) | {
        ("Base de datos", "MongoDB"),
        ("Base de datos", "Microsoft SQL Server"),
        ("Base de datos", "MySQL"),
    }
    so_tech_sub = so_tech_m[so_tech_m.apply(lambda r: (r["tipo_tecnologia"], r["tecnologia"]) in gob_techs_n30, axis=1)]
    q11_so_py = resumen_salarios(so_tech_sub, ["tipo_tecnologia", "tecnologia"])
    q11_so_py = q11_so_py[q11_so_py["n"] >= 30].copy()
    q11_so_py = pd.merge(
        q11_so_py,
        df_p1[["tipo_tecnologia", "tecnologia", "so_n_latam", "pct_adopcion_latam"]],
        on=["tipo_tecnologia", "tecnologia"],
        how="left",
    ).sort_values(["tipo_tecnologia", "mediana_usd"], ascending=[True, False])
    q11_so_py["fuente"] = "Stack Overflow LatAm 2024"

    df_q11_pub = pd.concat([q11_gob_py, q11_so_py], ignore_index=True)
    df_q11_pub = hacer_publicable(df_q11_pub, es_mixta=True)
    escribir_csv_publico(df_q11_pub, RES_DIR / "resumen_q11_tecnologia_vs_salario.csv")

    q12_sql = sql_res["q12_gob_modalidad_composicion_seniority"].copy()
    q12_sql_pub = hacer_publicable(q12_sql)
    escribir_csv_publico(q12_sql_pub, RES_DIR / "resumen_q12_modalidad_composicion_seniority.csv", fuentes={"gob"})

    q13_py = resumen_salarios(gob_sal, "categoria").sort_values("n", ascending=False)
    tot_cat = vac.groupby("categoria")["job_id"].nunique().reset_index(name="total_ofertas_publicadas")
    q13_py = pd.merge(tot_cat, q13_py, on="categoria", how="left")
    q13_py["estado_regla_n30"] = np.where(
        q13_py["n"] >= 30,
        "Válido N ≥ 30 (Inferencia)",
        np.where(q13_py["n"] >= 15, "Exploratorio N < 30 (Limitación muestral)", "No se publica (N < 15, regla de privacidad)"),
    )
    q13_py.to_csv(RES_INT_DIR / "resumen_q13_gob_categorias.csv", index=False, encoding="utf-8")
    q13_py_pub = hacer_publicable(q13_py)
    escribir_csv_publico(q13_py_pub, RES_DIR / "resumen_q13_gob_categorias.csv", fuentes={"gob"})

    # =========================================================================
    # 9. FUENTE ÚNICA DE CIFRAS (cifras_oficiales.json - PASO 2.1)
    # =========================================================================
    def _fi(n: int | float) -> str:
        return dinero(n).lstrip("-$") if n >= 0 else "-" + dinero(n).lstrip("-$")

    def _fp(p: float, dec: int = 1) -> str:
        return f"{numero(p, dec)}%"

    def _fm(v: float, dec: int = 0) -> str:
        return dinero(v, dec)

    cifras: dict[str, dict[str, object]] = {}

    # Metadata
    cifras["meta_fecha_estudio"] = {"val": "2026-12-26", "str": "2026-12-26"}
    cifras["meta_version"] = {"val": "1.21.8", "str": "1.21.8"}
    cifras["dolar_observado_bcch"] = {
        "val": DOLAR_OBSERVADO_BCCH,
        "str": _fm(DOLAR_OBSERVADO_BCCH, 2),
        "tipo": "constante_externa",
        "fuente": "Banco Central de Chile (BCCh) 2026-11-10"
    }

    # Cargar metadata de fase 3 si existe para denominadores raw
    f3_meta_file = BASE_DIR / "03_Fase_Procesar_Process" / "interno" / "resumen_validacion_fase3_interno.json"
    m_f3 = json.loads(f3_meta_file.read_text(encoding="utf-8"))

    # Denominadores Get on Board
    n_gob_raw = int(m_f3["st_gob"]["raw_total"])
    n_gob_scope = int(len(vac))
    n_gob_sal_raw = int(redondear(m_f3["st_gob"]["raw_con_salario_scope"], 0))
    n_gob_sal_val = int(len(gob_sal))
    n_gob_sal_anul = int(redondear(m_f3["st_gob"]["salarios_anulados"], 0))
    n_cl_tot = int((vac["alcance_geo"] == "Chile Local").sum())
    n_rem_tot = int((vac["alcance_geo"] == "Remoto sin país declarado").sum())
    pct_cl_tot = redondear(100.0 * n_cl_tot / n_gob_scope, 2)
    pct_rem_tot = redondear(100.0 * n_rem_tot / n_gob_scope, 2)
    n_hab_rows = int(len(hab))
    n_gob_con_tech = int(vac["menciona_tecnologia_flag"].sum())

    cifras["gob_total_raw"] = {"val": n_gob_raw, "str": _fi(n_gob_raw)}
    # Ronda 25: DATA_LICENSES.md se genera desde el registro y publica el nombre y la huella del archivo original
    # (no son cifras de datos: textos de identificación del archivo, que la fase 3 calcula al leerlo)
    cifras["gob_crudo_archivo"] = {"str": str(m_f3["st_gob"]["raw_archivo"])}
    cifras["gob_crudo_sha256"] = {"str": str(m_f3["st_gob"]["raw_sha256"])}
    cifras["gob_total_scope"] = {"val": n_gob_scope, "str": _fi(n_gob_scope)}
    cifras["gob_salarios_raw"] = {"val": n_gob_sal_raw, "str": _fi(n_gob_sal_raw)}
    cifras["gob_salarios_validos"] = {"val": n_gob_sal_val, "str": _fi(n_gob_sal_val), "n_str": f"N={_fi(n_gob_sal_val)}"}
    cifras["gob_chile_local_total"] = {"val": n_cl_tot, "str": _fi(n_cl_tot), "pct": pct_cl_tot, "pct_str": _fp(pct_cl_tot, 1)}
    cifras["gob_remoto_sin_pais_total"] = {"val": n_rem_tot, "str": _fi(n_rem_tot), "pct": pct_rem_tot, "pct_str": _fp(pct_rem_tot, 1)}
    cifras["gob_habilidades_rows"] = {"val": n_hab_rows, "str": _fi(n_hab_rows)}
    cifras["gob_con_tecnologia"] = {"val": n_gob_con_tech, "str": _fi(n_gob_con_tech)}

    # Denominadores Stack Overflow
    n_so_glob = int(m_f3["st_so"]["global_total"])
    n_so_latam = int(len(so))
    n_so_chile = int((so["pais"] == "Chile").sum())
    n_so_sal_val = int(len(so_sal))
    n_so_cl_sal_val = int((so_sal["pais"] == "Chile").sum())
    n_so_tech_rows = int(len(so_tech))

    cifras["so_global_total"] = {"val": n_so_glob, "str": _fi(n_so_glob)}
    cifras["so_latam_total"] = {"val": n_so_latam, "str": _fi(n_so_latam)}
    cifras["so_chile_total"] = {"val": n_so_chile, "str": _fi(n_so_chile), "n_str": f"N={_fi(n_so_chile)}"}
    cifras["so_latam_salarios_validos"] = {"val": n_so_sal_val, "str": _fi(n_so_sal_val), "n_str": f"N={_fi(n_so_sal_val)}"}
    cifras["so_chile_salarios_validos"] = {"val": n_so_cl_sal_val, "str": _fi(n_so_cl_sal_val), "n_str": f"N={_fi(n_so_cl_sal_val)}"}
    cifras["so_tecnologias_rows"] = {"val": n_so_tech_rows, "str": _fi(n_so_tech_rows)}

    n_paises_tot = int(so["pais"].nunique())
    n_paises_tlc = int((so_sal.groupby("pais").size() >= 30).sum())
    n_paises_sub_tlc = int((so_sal.groupby("pais").size() < 30).sum())
    cifras["so_latam_paises_total"] = {"val": n_paises_tot, "str": str(n_paises_tot)}
    cifras["so_paises_n30_n"] = {"val": n_paises_tlc, "str": str(n_paises_tlc)}
    cifras["so_paises_bajo_n30_n"] = {"val": n_paises_sub_tlc, "str": str(n_paises_sub_tlc)}
    _tam_pais = so_sal.groupby("pais").size().sort_values(ascending=False, kind="stable")
    _lista_n30 = [str(p) for p, n in _tam_pais.items() if n >= 30]
    _txt_n30 = ", ".join(_lista_n30[:-1]) + " y " + _lista_n30[-1] if len(_lista_n30) > 1 else "".join(_lista_n30)
    cifras["so_paises_n30_lista"] = {"val": len(_lista_n30), "str": _txt_n30}
    _lista_b30 = [str(p) for p, n in _tam_pais.items() if n < 30]
    _txt_b30p = ", ".join(_lista_b30[:-1]) + " y " + _lista_b30[-1] if len(_lista_b30) > 1 else "".join(_lista_b30)
    cifras["so_paises_bajo30_lista"] = {"val": len(_lista_b30), "str": _txt_b30p}

    # Denominadores DSS
    n_dss_tot = int(len(dss))
    n_dss_eeuu = int(len(dss_us))
    cifras["dss_total"] = {"val": n_dss_tot, "str": _fi(n_dss_tot)}
    cifras["dss_eeuu_total"] = {"val": n_dss_eeuu, "str": _fi(n_dss_eeuu)}

    # INE ESI 2025
    cifras["ine_mediana_clp"] = {
        "val": ine_mediana_clp,
        "str": _fm(ine_mediana_clp, 0),
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv"
    }
    cifras["ine_mediana_usd"] = {
        "val": ine_mediana_usd,
        "str": _fm(ine_mediana_usd, 0),
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv / BCCh"
    }
    cifras["ine_media_clp"] = {
        "val": ine_media_clp,
        "str": _fm(ine_media_clp, 0),
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv"
    }
    cifras["ine_media_usd"] = {
        "val": ine_media_usd,
        "str": _fm(ine_media_usd, 0),
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv / BCCh"
    }
    cifras["ine_mediana_usd_ref"] = {
        "val": ine_mediana_usd,
        "str": _fm(ine_mediana_usd, 0),
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv / BCCh"
    }
    cifras["ine_esi_mediana_clp"] = {
        "val": ine_mediana_clp,
        "str": f"{dinero(ine_mediana_clp)} CLP",
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv"
    }
    cifras["ine_esi_mediana_usd"] = {
        "val": ine_mediana_usd,
        "str": f"{dinero(redondear(ine_mediana_usd, 0))} USD",
        "tipo": "constante_externa",
        "fuente": "02_Fase_Preparar_Prepare/datos_crudos_raw/INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv / BCCh"
    }

    # Tecnologías principales (Demanda GOB / Adopción SO)
    def _tech_stats(tech_name: str, key_prefix: str) -> None:
        n_gob_t = int((hab["tecnologia"] == tech_name).sum())
        pct_gob_t = redondear(100.0 * n_gob_t / n_gob_scope, 2)
        cifras[f"{key_prefix}_gob_n"] = {"val": n_gob_t, "str": _fi(n_gob_t), "pct": pct_gob_t, "pct_str": _fp(pct_gob_t, 2)}
        if (df_p1["tecnologia"] == tech_name).any():
            row_p1 = df_p1.loc[df_p1["tecnologia"] == tech_name].iloc[0]
            pct_so_cl = float(row_p1["pct_adopcion_chile"])
            pct_so_lat = float(row_p1["pct_adopcion_latam"])
            cifras[f"{key_prefix}_so_chile_pct"] = {"val": pct_so_cl, "str": _fp(pct_so_cl, 2), "pct_str": _fp(pct_so_cl, 2)}
            cifras[f"{key_prefix}_so_latam_pct"] = {"val": pct_so_lat, "str": _fp(pct_so_lat, 2), "pct_str": _fp(pct_so_lat, 2)}
            # El estado frente a la meta del 20% sale de la misma consulta SQL que publica los CSV y el Excel
            cifras[f"{key_prefix}_estado_meta"] = {"val": 20.0, "str": str(row_p1["estado_objetivo_metrico_1"])}  # val = la meta del 20% que evalúa la etiqueta

    _tech_stats("SQL", "tech_sql")
    _tech_stats("AWS", "tech_aws")
    _tech_stats("Python", "tech_python")
    _tech_stats("Microsoft Azure", "tech_azure")
    _tech_stats("JavaScript", "tech_javascript")
    _tech_stats("TypeScript", "tech_typescript")
    _tech_stats("Google Cloud", "tech_google_cloud")
    _tech_stats("C#", "tech_csharp")
    _tech_stats("Swift", "tech_swift")
    _tech_stats("Elasticsearch", "tech_elasticsearch")
    _tech_stats("R", "tech_r")

    # Azure métricas específicas
    row_az = df_p1.loc[df_p1["tecnologia"] == "Microsoft Azure"].iloc[0]
    moe_az = float(row_az["moe95_pp_chile"])
    cifras["tech_azure_moe_chile"] = {"val": moe_az, "str": f"±{_fp(moe_az, 1)}".replace("%", " pp")}
    pct_gob_az = float(cifras["tech_azure_gob_n"]["pct"])
    pct_so_cl_az = float(cifras["tech_azure_so_chile_pct"]["val"])

    # Bandas Chile Local
    for sen in ["Semi-Senior", "Senior"]:
        row_s = p2_bandas_cl.loc[p2_bandas_cl["seniority_nivel"] == sen].iloc[0]
        s_norm = "semi_senior" if sen == "Semi-Senior" else "senior"
        n_s = int(row_s["n"])
        p25_s = float(row_s["p25_usd"])
        p50_s = float(row_s["mediana_usd"])
        p75_s = float(row_s["p75_usd"])
        cifras[f"banda_cl_{s_norm}_n"] = {"val": n_s, "str": _fi(n_s), "n_str": f"N={_fi(n_s)}"}
        cifras[f"banda_cl_{s_norm}_p25"] = {"val": p25_s, "str": _fm(p25_s, 0)}
        cifras[f"banda_cl_{s_norm}_mediana"] = {"val": p50_s, "str": _fm(p50_s, 0)}
        cifras[f"banda_cl_{s_norm}_p75"] = {"val": p75_s, "str": _fm(p75_s, 0)}

    m_semi_cl = float(cifras["banda_cl_semi_senior_mediana"]["val"])
    m_sr_cl = float(cifras["banda_cl_senior_mediana"]["val"])
    salto_cl_monto = redondear(m_sr_cl - m_semi_cl, 2)
    salto_cl_pct = redondear(100.0 * (m_sr_cl - m_semi_cl) / m_semi_cl, 1)
    cifras["salto_cl_semi_a_senior_monto"] = {"val": salto_cl_monto, "str": f"+{_fm(salto_cl_monto, 0)}"}
    cifras["salto_cl_semi_a_senior_pct"] = {"val": salto_cl_pct, "str": _fp(salto_cl_pct, 1), "pct_str": f"+{_fp(salto_cl_pct, 1)}"}

    # Bandas Remoto sin país declarado
    for sen in ["Semi-Senior", "Senior"]:
        row_s = p2_bandas_rem.loc[p2_bandas_rem["seniority_nivel"] == sen].iloc[0]
        s_norm = "semi_senior" if sen == "Semi-Senior" else "senior"
        n_s = int(row_s["n"])
        p25_s = float(row_s["p25_usd"])
        p50_s = float(row_s["mediana_usd"])
        p75_s = float(row_s["p75_usd"])
        cifras[f"banda_rem_{s_norm}_n"] = {"val": n_s, "str": _fi(n_s), "n_str": f"N={_fi(n_s)}"}
        cifras[f"banda_rem_{s_norm}_p25"] = {"val": p25_s, "str": _fm(p25_s, 0)}
        cifras[f"banda_rem_{s_norm}_mediana"] = {"val": p50_s, "str": _fm(p50_s, 0)}
        cifras[f"banda_rem_{s_norm}_p75"] = {"val": p75_s, "str": _fm(p75_s, 0)}

    # Salto GOB Total (Chile + remotas)
    row_tot_semi = p2_gob_tot.loc[p2_gob_tot["seniority_nivel"] == "Semi-Senior"].iloc[0]
    row_tot_sr = p2_gob_tot.loc[p2_gob_tot["seniority_nivel"] == "Senior"].iloc[0]
    n_tot_semi = int(row_tot_semi["n"])
    med_tot_semi = float(row_tot_semi["mediana_usd"])
    n_tot_sr = int(row_tot_sr["n"])
    med_tot_sr = float(row_tot_sr["mediana_usd"])
    salto_tot_monto = redondear(med_tot_sr - med_tot_semi, 2)
    salto_tot_pct = redondear(100.0 * (med_tot_sr - med_tot_semi) / med_tot_semi, 1)

    cifras["gob_total_semi_senior_mediana"] = {"val": med_tot_semi, "str": _fm(med_tot_semi, 0), "n": n_tot_semi, "n_str": f"N={_fi(n_tot_semi)}"}
    cifras["gob_total_senior_mediana"] = {"val": med_tot_sr, "str": _fm(med_tot_sr, 0), "n": n_tot_sr, "n_str": f"N={_fi(n_tot_sr)}"}
    cifras["gob_total_salto_senior_monto"] = {"val": salto_tot_monto, "str": f"+{_fm(salto_tot_monto, 0)}"}
    cifras["gob_total_salto_senior_pct"] = {"val": salto_tot_pct, "pct_str": f"+{_fp(salto_tot_pct, 1)}"}

    p75_tot_sr = float(gob_sal[gob_sal["seniority_nivel"] == "Senior"]["salario_mensual_usd"].quantile(0.75))
    p25_tot_semi = float(gob_sal[gob_sal["seniority_nivel"] == "Semi-Senior"]["salario_mensual_usd"].quantile(0.25))
    cifras["gob_total_senior_p75"] = {"val": p75_tot_sr, "str": _fm(p75_tot_sr, 0)}
    cifras["gob_total_semi_senior_p25"] = {"val": p25_tot_semi, "str": _fm(p25_tot_semi, 0)}

    # Modalidades GOB (Medianas agregadas)
    for mod in ["Presencial", "Híbrido", "Remoto Local", "Remoto Total"]:
        row_m = p3_gob_mod.loc[p3_gob_mod["modalidad_grupo"] == mod].iloc[0]
        m_norm = mod.lower().replace(" ", "_").replace("í", "i")
        n_m = int(row_m["n"])
        med_m = float(row_m["mediana_usd"])
        cifras[f"gob_modalidad_{m_norm}_mediana"] = {"val": med_m, "str": _fm(med_m, 0), "n": n_m, "n_str": f"N={_fi(n_m)}"}
        _p25m, _p75m = float(gob_sal.loc[gob_sal["modalidad_grupo"] == mod, "salario_mensual_usd"].quantile(0.25)), \
            float(gob_sal.loc[gob_sal["modalidad_grupo"] == mod, "salario_mensual_usd"].quantile(0.75))
        cifras[f"gob_modalidad_{m_norm}_p25"] = {"val": _p25m, "str": _fm(_p25m, 0)}
        cifras[f"gob_modalidad_{m_norm}_p75"] = {"val": _p75m, "str": _fm(_p75m, 0)}
        _ratio_m = med_m / ine_mediana_usd
        cifras[f"gob_modalidad_{m_norm}_ratio_ine"] = {"val": _ratio_m, "str": f"{numero(_ratio_m, 2)}x"}
        cifras[f"gob_modalidad_{m_norm}_brecha_ine_pct"] = {"val": 100 * (_ratio_m - 1), "str": "+" + _fp(100 * (_ratio_m - 1), 1)}  # brechas vs INE siempre con 1 decimal (regla R87)
        cifras[f"gob_modalidad_{m_norm}_mediana_clp"] = {"val": med_m * DOLAR_OBSERVADO_BCCH, "str": dinero(med_m * DOLAR_OBSERVADO_BCCH)}

    # Mediana de referencia del gráfico 02 (ronda 22, regla R98): la mediana de las medianas por tecnología de cada
    # fuente se calcula aquí, desde la tabla pública, y se publica; el gráfico la lee de las cifras oficiales
    _q11 = pd.read_csv(RES_DIR / "resumen_q11_tecnologia_vs_salario.csv")
    for _clave, _f in (("gob", "Get on Board 2026"), ("so", "Stack Overflow LatAm 2024")):
        _ref = float(_q11.loc[_q11["fuente"] == _f, "mediana_usd"].median())
        cifras[f"q11_mediana_referencia_{_clave}"] = {"val": _ref, "str": _fm(_ref, 0)}

    # Respuesta a P3 por modalidad (ronda 22): la pregunta nombra remoto, híbrido y presencial, así que la respuesta da la
    # mediana de cada modalidad de Get on Board con su N (frase única para sitio, README, cuaderno y documentos)
    _mods = [("Presencial", "presencial"), ("Híbrido", "hibrido"), ("Remoto Local", "remoto_local"), ("Remoto Total", "remoto_total")]
    _partes = [f"{nom} {cifras[f'gob_modalidad_{k}_mediana']['str']} USD ({cifras[f'gob_modalidad_{k}_mediana']['n_str']})" for nom, k in _mods]
    # val: la primera mediana de la frase (la regla R17 exige que val sea numérico y calce con el primer número de str)
    cifras["gob_modalidades_mediana_resumen"] = {"val": float(cifras["gob_modalidad_presencial_mediana"]["val"]), "str": ", ".join(_partes[:-1]) + " y " + _partes[-1]}

    # Remoto local Senior pct
    sub_rl = gob_sal[gob_sal["modalidad_grupo"] == "Remoto Local"]
    pct_rl_sr_lead = redondear(100.0 * sub_rl["seniority_nivel"].isin(["Senior", "Lead"]).sum() / len(sub_rl), 1)
    cifras["gob_remoto_local_senior_lead_pct"] = {"val": pct_rl_sr_lead, "str": _fp(pct_rl_sr_lead, 1), "pct_str": _fp(pct_rl_sr_lead, 1)}

    # Proporción Senior o Lead por alcance (todas las remotas sin país declarado, no solo Remoto Local)
    for _alc, _cl in (("Remoto sin país declarado", "gob_rem_sin_pais_senior_lead_pct"), ("Chile Local", "gob_chile_local_senior_lead_pct")):
        _sub = gob_sal[gob_sal["alcance_geo"] == _alc]
        _pct = redondear(100.0 * _sub["seniority_nivel"].isin(["Senior", "Lead"]).sum() / len(_sub), 1)
        cifras[_cl] = {"val": _pct, "str": _fp(_pct, 1)}

    # Países SO LatAm (calculados dinámicamente desde so_sal)
    norm_p = lambda x: re.sub(r"[^a-z]", "", x.lower().replace("é", "e").replace("á", "a").replace("ú", "u").replace("í", "i").replace("ó", "o"))
    for pais, grp in so_sal.groupby("pais"):
        p_slug = norm_p(pais)
        n_p = int(len(grp))
        med_p = redondear(float(grp["salario_mensual_usd"].median()), 2)
        cifras[f"so_{p_slug}_mediana"] = {
            "val": med_p,
            "str": _fm(med_p, 0),
            "n": n_p,
            "n_str": f"N={_fi(n_p)}",
        }

    # Q11A: mediana por tecnología en Get on Board (todos los niveles, N ≥ 30), para describir el gráfico 02 con cifras
    for _, r_q in df_q11_pub[(df_q11_pub["fuente"] == "Get on Board 2026") & df_q11_pub["mediana_usd"].notna()].iterrows():
        _slq = re.sub(r"[^a-z0-9]+", "_", str(r_q["tecnologia"]).lower().replace("microsoft ", "")).strip("_")
        cifras[f"q11a_{_slq}_mediana"] = {"val": float(r_q["mediana_usd"]), "str": _fm(float(r_q["mediana_usd"]), 0),
                                         "n": int(r_q["n"]), "n_str": f"N={_fi(int(r_q['n']))}"}

    # P4, tamaño de empresa en Stack Overflow LatAm (grupos agregados): la respuesta escrita a P4 los usa
    _slug_tam = {"Freelancer o pequeña (1-99)": "pequena", "Mediana (100-999)": "mediana", "Grande (1.000+)": "grande"}
    for _, r_t in p4_so_org.iterrows():
        _sl = _slug_tam[str(r_t["org_size_grupo"])]
        cifras[f"so_tamano_{_sl}_mediana"] = {"val": float(r_t["mediana_usd"]), "str": _fm(float(r_t["mediana_usd"]), 0),
                                              "n": int(r_t["n"]), "n_str": f"N={_fi(int(r_t['n']))}",
                                              "grupo": {"pequena": "freelancers y empresas pequeñas", "mediana": "empresas medianas", "grande": "empresas grandes"}[_sl] + " (" + re.search(r"\((.*)\)", str(r_t["org_size_grupo"])).group(1) + " empleados)"}

    # DSS EE.UU. por año
    for _, r_yr in df_dss_us_years.iterrows():
        yr_val = int(r_yr["work_year"])
        n_yr = int(r_yr["n"])
        med_yr = float(r_yr["mediana_usd"])
        pct_sen_yr = float(r_yr["pct_senior"])
        cifras[f"dss_eeuu_{yr_val}_mediana"] = {
            "val": med_yr,
            "str": _fm(med_yr, 0),
            "n": n_yr,
            "n_str": f"N={_fi(n_yr)}",
            "pct_senior": pct_sen_yr,
            "pct_senior_str": _fp(pct_sen_yr, 1),
        }
        cifras[f"dss_eeuu_{yr_val}_n"] = {
            "val": n_yr,
            "str": _fi(n_yr),
            "n_str": f"N={_fi(n_yr)}",
        }

    cifras["dss_eeuu_registros"] = cifras["dss_eeuu_total"]

    # Aliases de compatibilidad y visualización
    cifras["gob_sql_pct"] = {"val": float(cifras["tech_sql_gob_n"]["pct"]), "str": _fp(float(cifras["tech_sql_gob_n"]["pct"]), 1), "pct_str": _fp(float(cifras["tech_sql_gob_n"]["pct"]), 2)}
    cifras["gob_aws_pct"] = {"val": float(cifras["tech_aws_gob_n"]["pct"]), "str": _fp(float(cifras["tech_aws_gob_n"]["pct"]), 1), "pct_str": _fp(float(cifras["tech_aws_gob_n"]["pct"]), 2)}
    cifras["gob_python_pct"] = {"val": float(cifras["tech_python_gob_n"]["pct"]), "str": _fp(float(cifras["tech_python_gob_n"]["pct"]), 1), "pct_str": _fp(float(cifras["tech_python_gob_n"]["pct"]), 2)}
    cifras["gob_azure_pct"] = {"val": float(cifras["tech_azure_gob_n"]["pct"]), "str": _fp(float(cifras["tech_azure_gob_n"]["pct"]), 1), "pct_str": _fp(float(cifras["tech_azure_gob_n"]["pct"]), 2)}
    cifras["gob_javascript_pct"] = {"val": float(cifras["tech_javascript_gob_n"]["pct"]), "str": _fp(float(cifras["tech_javascript_gob_n"]["pct"]), 1), "pct_str": _fp(float(cifras["tech_javascript_gob_n"]["pct"]), 2)}

    # Pct tecnologías por alcance (Chile Local vs Remoto)
    row_sql_p1 = df_p1.loc[df_p1["tecnologia"] == "SQL"].iloc[0]
    row_aws_p1 = df_p1.loc[df_p1["tecnologia"] == "AWS"].iloc[0]
    row_py_p1 = df_p1.loc[df_p1["tecnologia"] == "Python"].iloc[0]
    row_az_p1 = df_p1.loc[df_p1["tecnologia"] == "Microsoft Azure"].iloc[0]
    cifras["gob_sql_chile_pct"] = {"val": float(row_sql_p1["pct_gob_chile_local"]), "str": _fp(float(row_sql_p1["pct_gob_chile_local"]), 1)}
    cifras["gob_sql_remoto_pct"] = {"val": float(row_sql_p1["pct_gob_remoto"]), "str": _fp(float(row_sql_p1["pct_gob_remoto"]), 1)}
    cifras["gob_aws_chile_pct"] = {"val": float(row_aws_p1["pct_gob_chile_local"]), "str": _fp(float(row_aws_p1["pct_gob_chile_local"]), 1)}
    cifras["gob_aws_remoto_pct"] = {"val": float(row_aws_p1["pct_gob_remoto"]), "str": _fp(float(row_aws_p1["pct_gob_remoto"]), 1)}
    cifras["gob_python_chile_pct"] = {"val": float(row_py_p1["pct_gob_chile_local"]), "str": _fp(float(row_py_p1["pct_gob_chile_local"]), 1)}
    cifras["gob_python_remoto_pct"] = {"val": float(row_py_p1["pct_gob_remoto"]), "str": _fp(float(row_py_p1["pct_gob_remoto"]), 1)}
    cifras["gob_azure_chile_pct"] = {"val": float(row_az_p1["pct_gob_chile_local"]), "str": _fp(float(row_az_p1["pct_gob_chile_local"]), 1)}
    cifras["gob_azure_remoto_pct"] = {"val": float(row_az_p1["pct_gob_remoto"]), "str": _fp(float(row_az_p1["pct_gob_remoto"]), 1)}
    for _tech, _slug in (("TypeScript", "typescript"), ("Google Cloud", "gcp")):
        _row = df_p1.loc[df_p1["tecnologia"] == _tech].iloc[0]
        cifras[f"gob_{_slug}_chile_pct"] = {"val": float(_row["pct_gob_chile_local"]), "str": _fp(float(_row["pct_gob_chile_local"]), 1)}
        cifras[f"gob_{_slug}_remoto_pct"] = {"val": float(_row["pct_gob_remoto"]), "str": _fp(float(_row["pct_gob_remoto"]), 1)}

    cifras["gob_senior_salario_mediano"] = {"val": med_tot_sr, "str": _fm(med_tot_sr, 0)}
    cifras["gob_semisenior_salario_mediano"] = {"val": med_tot_semi, "str": _fm(med_tot_semi, 0)}
    med_gob_tot = float(gob_sal["salario_mensual_usd"].median())
    cifras["gob_salario_mediano_total"] = {"val": med_gob_tot, "str": _fm(med_gob_tot, 0)}
    cifras["gob_salto_senior_vs_semisenior_pct"] = {"val": salto_tot_pct, "str": _fp(salto_tot_pct, 1), "pct_str": f"+{_fp(salto_tot_pct, 1)}"}
    cifras["gob_remoto_local_salario_mediano"] = {"val": float(cifras["gob_modalidad_remoto_local_mediana"]["val"]), "str": _fm(float(cifras["gob_modalidad_remoto_local_mediana"]["val"]), 0)}
    cifras["gob_remoto_local_pct_senior_lead"] = {"val": pct_rl_sr_lead, "str": _fp(pct_rl_sr_lead, 1)}

    pct_con_sal = redondear(100.0 * n_gob_sal_val / n_gob_scope, 2)
    cifras["gob_pct_con_salario"] = {"val": pct_con_sal, "str": _fp(pct_con_sal, 1)}
    n_jr_tot = int((gob_sal["seniority_nivel"] == "Junior").sum())
    n_lead_tot = int((gob_sal["seniority_nivel"] == "Lead").sum())
    cifras["gob_junior_n"] = {"val": n_jr_tot, "str": _fi(n_jr_tot)}
    cifras["gob_lead_n"] = {"val": n_lead_tot, "str": _fi(n_lead_tot)}
    cifras["so_chile_salario_mediano"] = {"val": float(cifras["so_chile_mediana"]["val"]), "str": _fm(float(cifras["so_chile_mediana"]["val"]), 0)}

    # Ratios INE
    ratio_semi_ine = redondear(m_semi_cl / ine_mediana_usd, 2)
    ratio_sr_ine = redondear(m_sr_cl / ine_mediana_usd, 2)
    ratio_tot_ine = redondear(float(p3_gob_geo.loc[p3_gob_geo["alcance_geo"] == "Chile Local", "mediana_usd"].iloc[0]) / ine_mediana_usd, 2)
    cifras["salto_cl_semi_vs_ine_ratio"] = {"val": ratio_semi_ine, "str": f"{numero(ratio_semi_ine, 2)}x"}
    cifras["salto_cl_senior_vs_ine_ratio"] = {"val": ratio_sr_ine, "str": f"{numero(ratio_sr_ine, 2)}x"}
    cifras["salto_cl_total_vs_ine_ratio"] = {"val": ratio_tot_ine, "str": f"{numero(ratio_tot_ine, 2)}x"}
    m_gob_sin = redondear(float(gob_sal["salario_mensual_usd"].mean()), 2)
    gob_exp = gob_sal.merge(hab, on="job_id", how="left")  # mismo LEFT JOIN que la consulta SQL Q01
    m_gob_con = redondear(float(gob_exp["salario_mensual_usd"].mean()), 2)
    sesgo_gob = redondear(m_gob_con - m_gob_sin, 2)

    m_so_sin = redondear(float(so_sal["salario_mensual_usd"].mean()), 2)
    so_exp = so_sal.merge(so_tech, on="ResponseId", how="left")  # mismo LEFT JOIN que la consulta SQL Q01
    m_so_con = redondear(float(so_exp["salario_mensual_usd"].mean()), 2)
    sesgo_so = redondear(m_so_con - m_so_sin, 2)

    cifras["gob_media_sin_dup"] = {"val": m_gob_sin, "str": _fm(m_gob_sin, 2)}
    cifras["so_media_sin_dup"] = {"val": m_so_sin, "str": _fm(m_so_sin, 2)}
    cifras["gob_media_con_dup"] = {"val": m_gob_con, "str": _fm(m_gob_con, 2)}
    cifras["so_media_con_dup"] = {"val": m_so_con, "str": _fm(m_so_con, 2)}
    cifras["gob_sesgo_dup"] = {"val": sesgo_gob, "str": f"+{_fm(sesgo_gob, 2)}"}
    cifras["so_sesgo_dup"] = {"val": sesgo_so, "str": f"+{_fm(sesgo_so, 2)}"}
    # Salto acumulado 10+ años en Stack Overflow
    med_so_01 = float(p2_so.loc[p2_so["tramo_experiencia"] == "0-1 años (<2)", "mediana_usd"].iloc[0])
    med_so_10 = float(p2_so.loc[p2_so["tramo_experiencia"] == "10+ años", "mediana_usd"].iloc[0])
    so_salto_10 = redondear((med_so_10 - med_so_01) / med_so_01 * 100.0, 1)
    cifras["so_salto_acumulado_10anios_pct"] = {"val": so_salto_10, "str": f"+{_fp(so_salto_10, 1)}"}
    # P2: salto porcentual entre tramos consecutivos de Stack Overflow LatAm y el tramo con el mayor salto
    _orden = ["0-1 años (<2)", "2-4 años", "5-9 años", "10+ años"]
    _med = [float(p2_so.loc[p2_so["tramo_experiencia"] == t, "mediana_usd"].iloc[0]) for t in _orden]
    _saltos = [((a, b), redondear((mb - ma) / ma * 100.0, 1)) for (a, ma), (b, mb) in zip(zip(_orden, _med), zip(_orden[1:], _med[1:]))]
    (_t0, _t1), _sm = max(_saltos, key=lambda x: x[1])
    _t0, _t1 = (re.sub(r"\s*\(.*\)$", "", x) for x in (_t0, _t1))  # sin «(<2)»: el texto va también al HTML
    cifras["so_mayor_salto_tramo"] = {"val": _sm, "str": f"+{_fp(_sm, 1)}", "desde": _t0, "hasta": _t1,
                                      "texto": f"de {_t0} a {_t1} (+{_fp(_sm, 1)})"}

    # Prima Cloud vs SQL en Stack Overflow
    med_so_aws = float(q11_so_py.loc[q11_so_py["tecnologia"] == "AWS", "mediana_usd"].iloc[0])
    med_so_sql = float(q11_so_py.loc[q11_so_py["tecnologia"] == "SQL", "mediana_usd"].iloc[0])
    so_prima_aws_usd = redondear(med_so_aws - med_so_sql, 2)
    so_prima_aws_pct = redondear(so_prima_aws_usd / med_so_sql * 100.0, 2)
    cifras["so_prima_aws_vs_sql_usd"] = {"val": so_prima_aws_usd, "monto_int": int(redondear(so_prima_aws_usd, 0)), "str": f"+{_fm(so_prima_aws_usd, 0)} USD"}
    cifras["so_prima_aws_vs_sql_pct"] = {"val": so_prima_aws_pct, "pct": redondear(so_prima_aws_pct, 1), "str": f"+{_fp(so_prima_aws_pct, 1)}"}

    # Prima Cloud vs SQL en Get on Board
    med_gob_aws = float(q11_gob_py.loc[q11_gob_py["tecnologia"] == "AWS", "mediana_usd"].iloc[0])
    med_gob_sql = float(q11_gob_py.loc[q11_gob_py["tecnologia"] == "SQL", "mediana_usd"].iloc[0])
    gob_prima_aws_usd = redondear(med_gob_aws - med_gob_sql, 1)
    gob_prima_aws_pct = redondear(gob_prima_aws_usd / med_gob_sql * 100.0, 2)
    cifras["gob_prima_aws_vs_sql_pct"] = {"val": gob_prima_aws_pct, "pct": redondear(gob_prima_aws_pct, 1), "str": f"+{_fp(gob_prima_aws_pct, 1)}"}
    cifras["gob_prima_aws_vs_sql_usd"] = {"val": gob_prima_aws_usd, "str": f"+{_fm(gob_prima_aws_usd, 0)} USD"}

    # Brecha Remoto sin país declarado vs Chile Local en Get on Board
    med_gob_remoto_gen = float(gob_sal.loc[gob_sal["alcance_geo"] == "Remoto sin país declarado", "salario_mensual_usd"].median())
    med_gob_local_gen = float(gob_sal.loc[gob_sal["alcance_geo"] == "Chile Local", "salario_mensual_usd"].median())
    gob_brecha_rem_loc_usd = redondear(med_gob_remoto_gen - med_gob_local_gen, 1)
    gob_brecha_rem_loc_pct = redondear(gob_brecha_rem_loc_usd / med_gob_local_gen * 100.0, 2)
    cifras["gob_brecha_remoto_vs_chile_local_pct"] = {"val": gob_brecha_rem_loc_pct, "pct": redondear(gob_brecha_rem_loc_pct, 1), "str": f"+{_fp(gob_brecha_rem_loc_pct, 1)}"}
    cifras["gob_brecha_remoto_vs_chile_local_usd"] = {"val": gob_brecha_rem_loc_usd, "str": f"+{_fm(gob_brecha_rem_loc_usd, 0)} USD"}

    # Data Science Salaries 2024
    dss_2024 = dss_us[dss_us["work_year"] == 2024]["salary_yearly_usd"]  # el estudio usa solo EE.UU.
    dss_med_anual = float(dss_2024.median())
    dss_med_mensual = redondear(dss_med_anual / 12.0, 1)
    cifras["dss_2024_mediana_anual_usd"] = {"val": dss_med_anual, "str": f"{_fm(dss_med_anual, 0)} USD"}
    cifras["dss_2024_mediana_mensual_usd"] = {"val": dss_med_mensual, "str": f"{_fm(dss_med_mensual, 0)} USD"}

    # Intervalos bootstrap diferencias
    row_diff_sr = df_diff.loc[df_diff["comparacion"].str.contains("Senior Remoto")].iloc[0]
    diff_val_sr = float(row_diff_sr["diferencia_observada_usd"])
    inf_val_sr = float(row_diff_sr["ic95_inf_usd"])
    sup_val_sr = float(row_diff_sr["ic95_sup_usd"])
    cifras["ic_senior_remoto_vs_local_diff"] = {"val": diff_val_sr, "str": f"+{_fm(diff_val_sr, 0)}"}
    cifras["ic_senior_remoto_vs_local_inf"] = {"val": inf_val_sr, "str": _fm(inf_val_sr, 0)}
    cifras["ic_senior_remoto_vs_local_sup"] = {"val": sup_val_sr, "str": _fm(sup_val_sr, 0)}

    # Aliases semánticos documentales
    cifras["so_total_latam"] = cifras["so_latam_total"]
    cifras["so_total_latam_salarios"] = cifras["so_latam_salarios_validos"]
    cifras["dss_total_registros"] = cifras["dss_total"]
    cifras["ratio_cl_semi_vs_ine_mediana"] = cifras["salto_cl_semi_vs_ine_ratio"]

    med_cl_semi_val = float(cifras["banda_cl_semi_senior_mediana"]["val"])
    med_ine_val = float(cifras["ine_esi_mediana_usd"]["val"])
    salto_ine_pct = redondear((med_cl_semi_val - med_ine_val) / med_ine_val * 100.0, 1)
    cifras["salto_cl_semi_vs_ine_pct"] = {"val": salto_ine_pct, "str": _fp(salto_ine_pct, 1), "pct_str": f"+{_fp(salto_ine_pct, 1)}"}

    tot_crudos = int(n_gob_raw + n_so_glob + n_dss_tot + len(ine))
    cifras["total_registros_crudos"] = {"val": tot_crudos, "str": numero(tot_crudos, 0)}

    sal_min_filtro = int(redondear(m_f3["umbrales"]["gob_salario_min_mensual_usd"], 0))
    cifras["salario_min_filtro_usd"] = {
        "val": sal_min_filtro,
        "str": dinero(sal_min_filtro),
        "tipo": "constante_externa",
        "fuente": "Protocolo Metodológico - Umbral Piso Salarial"
    }
    for _clave, _origen in (("so_filtro_anual_min_usd", "so_salario_min_anual_usd"), ("so_filtro_anual_max_usd", "so_salario_max_anual_usd")):
        _v = int(m_f3["umbrales"][_origen])
        cifras[_clave] = {"val": _v, "str": dinero(_v), "tipo": "constante_externa",
                          "fuente": "Protocolo Metodológico - Rango anual plausible en Stack Overflow"}
    # Sensibilidad al piso anual de Stack Overflow (auditoría externa, m5): con el piso del protocolo entran sueldos de
    # menos de 100 USD al mes, casi seguro errores de unidad. Se publica cuánto cambian las medianas con un piso más alto
    # en vez de cambiar el piso, que movería todas las cifras ya publicadas en Kaggle y Tableau.
    PISO_SENSIBILIDAD_ANUAL_USD = 6000
    _alto = so_sal[so_sal["salario_mensual_usd"] * 12 >= PISO_SENSIBILIDAD_ANUAL_USD]
    _cl_todos = so_sal[so_sal["pais"] == "Chile"]["salario_mensual_usd"]
    _cl_alto = _alto[_alto["pais"] == "Chile"]["salario_mensual_usd"]
    cifras["so_sens_piso_anual"] = {"val": PISO_SENSIBILIDAD_ANUAL_USD, "str": dinero(PISO_SENSIBILIDAD_ANUAL_USD),
                                    "usd": f"{dinero(PISO_SENSIBILIDAD_ANUAL_USD)} USD"}
    _n_fuera = int(len(so_sal) - len(_alto))
    cifras["so_sens_piso_excluidos_n"] = {"val": _n_fuera, "str": numero(_n_fuera, 0)}
    for _k, _serie in (("so_sens_piso_latam_base_mediana", so_sal["salario_mensual_usd"]),
                       ("so_sens_piso_latam_mediana", _alto["salario_mensual_usd"]), ("so_sens_piso_cl_mediana", _cl_alto)):
        _m = float(_serie.median())
        cifras[_k] = {"val": _m, "str": dinero(_m), "usd": f"{dinero(_m)} USD", "n": int(len(_serie)), "n_str": f"N={numero(len(_serie), 0)}"}
    cifras["so_sens_piso_cl_excluidos_n"] = {"val": int(len(_cl_todos) - len(_cl_alto)), "str": numero(len(_cl_todos) - len(_cl_alto), 0)}
    cifras["umbral_n30_n"] = {
        "val": 30,
        "str": "N ≥ 30",
        "tipo": "constante_externa",
        "fuente": "Regla práctica del curso Google Data Analytics (Curso 4, Módulo 1)"
    }
    cifras["meta_mejora_pct"] = {
        "val": 20.0,
        "str": "20%",
        "tipo": "constante_externa",
        "fuente": "Objetivo Métrico de Negocio - Presencia >=20%"
    }

    cifras["gob_cl_semi_senior_mediana"] = cifras["banda_cl_semi_senior_mediana"]
    cifras["gob_cl_semi_senior_n"] = cifras["banda_cl_semi_senior_n"]
    cifras["gob_cl_semi_senior_p25"] = cifras["banda_cl_semi_senior_p25"]
    cifras["gob_cl_semi_senior_p75"] = cifras["banda_cl_semi_senior_p75"]
    cifras["gob_cl_senior_mediana"] = cifras["banda_cl_senior_mediana"]
    cifras["gob_cl_senior_n"] = cifras["banda_cl_senior_n"]
    cifras["gob_cl_senior_p25"] = cifras["banda_cl_senior_p25"]
    cifras["gob_cl_senior_p75"] = cifras["banda_cl_senior_p75"]

    cifras["gob_semi_local_mediana"] = cifras["banda_cl_semi_senior_mediana"]
    cifras["gob_senior_local_mediana"] = cifras["banda_cl_senior_mediana"]
    cifras["gob_semi_remoto_mediana"] = cifras["banda_rem_semi_senior_mediana"]
    cifras["gob_senior_remoto_mediana"] = cifras["banda_rem_senior_mediana"]

    cifras["gob_azure_n"] = cifras["tech_azure_gob_n"]
    cifras["gob_gcp_n"] = cifras["tech_google_cloud_gob_n"]
    cifras["gob_gcp_pct"] = {"val": float(cifras["tech_google_cloud_gob_n"]["pct"]), "str": _fp(float(cifras["tech_google_cloud_gob_n"]["pct"]), 1), "pct_str": cifras["tech_google_cloud_gob_n"]["pct_str"]}

    n_cl_tot_float = float(n_cl_tot)
    n_rem_tot_float = float(n_rem_tot)
    m_hab_vac = hab.merge(vac, on="job_id")
    js_cl_count = float(m_hab_vac.loc[(m_hab_vac["alcance_geo"] == "Chile Local") & (m_hab_vac["tecnologia"] == "JavaScript"), "job_id"].nunique())
    js_rem_count = float(m_hab_vac.loc[(m_hab_vac["alcance_geo"] == "Remoto sin país declarado") & (m_hab_vac["tecnologia"] == "JavaScript"), "job_id"].nunique())
    js_cl_pct = redondear(js_cl_count / n_cl_tot_float * 100.0, 1)
    js_rem_pct = redondear(js_rem_count / n_rem_tot_float * 100.0, 1)
    cifras["gob_js_chile_pct"] = {"val": js_cl_pct, "str": f"{numero(js_cl_pct, 1)}%"}
    cifras["gob_js_remoto_pct"] = {"val": js_rem_pct, "str": f"{numero(js_rem_pct, 1)}%"}

    # Saltos
    med_cl_sr = float(cifras["banda_cl_senior_mediana"]["val"])
    salto_cl_semi_monto = float(med_cl_sr - med_cl_semi_val)
    salto_cl_semi_pct = redondear(salto_cl_semi_monto / med_cl_semi_val * 100.0, 1)
    cifras["gob_cl_salto_semi_senior_pct"] = {"val": salto_cl_semi_pct, "str": _fp(salto_cl_semi_pct, 1), "pct_str": f"+{_fp(salto_cl_semi_pct, 1)}"}
    cifras["gob_cl_salto_semi_senior_monto"] = {"val": salto_cl_semi_monto, "str": f"+{_fm(salto_cl_semi_monto, 0)} USD"}

    med_tot_sr = float(cifras["banda_tot_senior_mediana"]["val"]) if "banda_tot_senior_mediana" in cifras else float(cifras["gob_total_senior_mediana"]["val"])
    med_tot_semi = float(cifras["banda_tot_semi_senior_mediana"]["val"]) if "banda_tot_semi_senior_mediana" in cifras else float(cifras["gob_total_semi_senior_mediana"]["val"])
    salto_tot_semi_monto = float(med_tot_sr - med_tot_semi)
    salto_tot_semi_pct = redondear(salto_tot_semi_monto / med_tot_semi * 100.0, 1)
    cifras["gob_total_salto_semi_senior_pct"] = {"val": salto_tot_semi_pct, "str": _fp(salto_tot_semi_pct, 1), "pct_str": f"+{_fp(salto_tot_semi_pct, 1)}"}
    cifras["gob_total_salto_semi_senior_monto"] = {"val": salto_tot_semi_monto, "str": f"+{_fm(salto_tot_semi_monto, 0)} USD"}


    # Cloud Senior
    sr_jobs = gob_sal[gob_sal["seniority_nivel"] == "Senior"]
    cloud_jids = set(hab.loc[hab["tipo_tecnologia"] == "Cloud", "job_id"])
    sr_cloud = sr_jobs[sr_jobs["job_id"].isin(cloud_jids)]
    sr_no_cloud = sr_jobs[~sr_jobs["job_id"].isin(cloud_jids)]
    med_sr_cloud = float(sr_cloud["salario_mensual_usd"].median())
    med_sr_no_cloud = float(sr_no_cloud["salario_mensual_usd"].median())
    diff_sr_cloud = float(med_sr_cloud - med_sr_no_cloud)
    n_sr_cloud = int(len(sr_cloud))
    n_sr_no_cloud = int(len(sr_no_cloud))

    cifras["gob_senior_cloud_mediana"] = {"val": med_sr_cloud, "str": _fm(med_sr_cloud, 0)}
    cifras["gob_senior_sin_cloud_mediana"] = {"val": med_sr_no_cloud, "str": _fm(med_sr_no_cloud, 0)}
    cifras["gob_senior_cloud_diff"] = {"val": diff_sr_cloud, "str": f"+{_fm(diff_sr_cloud, 0)}"}
    cifras["gob_senior_cloud_n"] = {"val": n_sr_cloud, "str": _fi(n_sr_cloud), "n_str": f"N={_fi(n_sr_cloud)}"}
    cifras["gob_senior_sin_cloud_n"] = {"val": n_sr_no_cloud, "str": _fi(n_sr_no_cloud), "n_str": f"N={_fi(n_sr_no_cloud)}"}

    # Cifras de la capa de publicación (Kaggle y Tableau)
    def _fd(v: float) -> str:
        return f"+{_fm(v, 0)}" if v >= 0 else _fm(v, 0)

    _pcl = pub_cl.set_index("seniority_nivel")
    _prem = pub_rem.set_index("seniority_nivel")
    for _niv, _k in [(SEMI_SENIOR, "semi_senior"), (SENIOR_LEAD, "senior_lead")]:
        _r = _pcl.loc[_niv]
        cifras[f"pub_cl_{_k}_n"] = {"val": int(_r["n"]), "str": _fi(int(_r["n"])), "n_str": f"N={_fi(int(_r['n']))}"}
        for _c in ("mediana", "p25", "p75"):
            cifras[f"pub_cl_{_k}_{_c}"] = {"val": float(_r[f"{_c}_usd"]), "str": _fm(float(_r[f"{_c}_usd"]), 0)}
    cifras["pub_cl_junior_trainee_n"] = {"val": int(_pcl.loc[JUNIOR_TRAINEE, "n"]), "str": _fi(int(_pcl.loc[JUNIOR_TRAINEE, "n"])), "n_str": f"N={_fi(int(_pcl.loc[JUNIOR_TRAINEE, 'n']))}"}
    _salto = redondear((float(_pcl.loc[SENIOR_LEAD, "mediana_usd"]) / float(_pcl.loc[SEMI_SENIOR, "mediana_usd"]) - 1) * 100.0, 1)
    cifras["pub_cl_salto_semi_senior_lead_pct"] = {"val": _salto, "str": f"+{_fp(_salto, 1)}"}
    for _niv, _k in [(SENIOR_LEAD, "senior_lead"), (RESTO, "resto")]:
        _r = _prem.loc[_niv]
        cifras[f"pub_rem_{_k}_n"] = {"val": int(_r["n"]), "str": _fi(int(_r["n"])), "n_str": f"N={_fi(int(_r['n']))}"}
        for _c in ("mediana", "p25", "p75"):
            cifras[f"pub_rem_{_k}_{_c}"] = {"val": float(_r[f"{_c}_usd"]), "str": _fm(float(_r[f"{_c}_usd"]), 0)}
    _d, _lo, _hi, _conc = pub_ic_sl
    # Regla R97 (ronda 22): cada diferencia con IC 95% lleva su lectura («concluyente» / «no concluyente») en la propia
    # cifra; toda pieza que la cite debe escribir esa lectura junto a ella
    cifras["pub_ic_senior_lead_diff"] = {"val": float(_d), "str": _fd(float(_d)), "lectura": "concluyente" if _conc else "no concluyente"}
    cifras["pub_ic_senior_lead_inf"] = {"val": float(_lo), "str": _fm(float(_lo), 0)}
    cifras["pub_ic_senior_lead_sup"] = {"val": float(_hi), "str": _fm(float(_hi), 0)}
    # Total de Get on Board con los grupos que publican Tableau y Kaggle (Senior + Lead; Junior + Trainee + Semi-Senior)
    _ptot = pub_tot.set_index("seniority_nivel")
    for _niv, _k in [(SENIOR_LEAD, "senior_lead"), (RESTO, "resto")]:
        cifras[f"pub_tot_{_k}_n"] = {"val": int(_ptot.loc[_niv, "n"]), "str": _fi(int(_ptot.loc[_niv, "n"]))}
        cifras[f"pub_tot_{_k}_mediana"] = {"val": float(_ptot.loc[_niv, "mediana_usd"]), "str": _fm(float(_ptot.loc[_niv, "mediana_usd"]), 0)}
    _salto_tot = redondear((float(_ptot.loc[SENIOR_LEAD, "mediana_usd"]) / float(_ptot.loc[RESTO, "mediana_usd"]) - 1) * 100.0, 1)
    cifras["pub_tot_salto_pct"] = {"val": _salto_tot, "str": f"+{_fp(_salto_tot, 1)}"}
    cifras["pub_ic_senior_lead_lectura"] = {"val": int(bool(_conc)), "str": ("la diferencia es concluyente, así que la mayor proporción de cargos Senior + Lead en remoto no alcanza para explicar toda la brecha"
                                                                        if _conc else "la diferencia no es concluyente con estos datos")}
    _sl_jobs = gob_pub[gob_pub["seniority_pub2"] == SENIOR_LEAD]
    _sl_cloud = _sl_jobs[_sl_jobs["job_id"].isin(cloud_jids)]
    _sl_no_cloud = _sl_jobs[~_sl_jobs["job_id"].isin(cloud_jids)]
    _m1, _m2 = float(_sl_cloud["salario_mensual_usd"].median()), float(_sl_no_cloud["salario_mensual_usd"].median())
    _d_cloud, _lo_cloud, _hi_cloud, _conc_cloud = pub_ic_cloud
    cifras["pub_sl_cloud_mediana"] = {"val": _m1, "str": _fm(_m1, 0)}
    cifras["pub_sl_sin_cloud_mediana"] = {"val": _m2, "str": _fm(_m2, 0)}
    cifras["pub_sl_cloud_diff"] = {"val": float(_d_cloud), "str": _fd(float(_d_cloud)), "lectura": "concluyente" if _conc_cloud else "no concluyente"}
    cifras["pub_sl_cloud_inf"] = {"val": float(_lo_cloud), "str": _fm(float(_lo_cloud), 0)}
    cifras["pub_sl_cloud_sup"] = {"val": float(_hi_cloud), "str": _fm(float(_hi_cloud), 0)}
    for _k in ("pub_ic_senior_lead", "pub_sl_cloud"):
        _c = cifras[f"{_k}_diff"]
        # Un intervalo con un extremo exactamente en 0 queda en el límite: con otra semilla del bootstrap puede incluir
        # valores negativos o no; se dice, en vez de presentarlo como un «no concluyente» firme (auditoría externa, m2).
        _c["en_el_limite"] = _c["lectura"] == "no concluyente" and 0.0 in (cifras[f"{_k}_inf"]["val"], cifras[f"{_k}_sup"]["val"])
        _limite = ", en el límite (el intervalo toca el 0)" if _c["en_el_limite"] else ""
        # Cada extremo lleva su moneda: en Chile «$» solo se lee como pesos (auditoría Antigravity 1.21.2, m1).
        _c["ic"] = f"IC 95%: [{cifras[f'{_k}_inf']['str']} USD, {cifras[f'{_k}_sup']['str']} USD], {_c['lectura']}{_limite}"

    # Top tecnologías (ordenado desc por ofertas GOB)
    df_p1_sorted = df_p1.sort_values(by="gob_n_ofertas", ascending=False).reset_index(drop=True)
    for k in (1, 2, 3):
        row_top = df_p1_sorted.iloc[k - 1]
        top_name = str(row_top["tecnologia"])
        top_n = int(row_top["gob_n_ofertas"])
        top_pct = float(row_top["pct_demanda_gob_total"])
        cifras[f"tecnologia_top{k}_nombre"] = {"nombre": top_name, "str": top_name}
        cifras[f"tecnologia_top{k}_n"] = {"val": top_n, "str": _fi(top_n), "n_str": f"N={_fi(top_n)}"}
        cifras[f"tecnologia_top{k}_pct"] = {"val": top_pct, "str": _fp(top_pct, 1), "pct_str": _fp(top_pct, 2)}
    # Conteos citados en los textos (sitio, README, cuaderno y documentos): se calculan aquí, nunca se teclean
    def _palabra(n: int) -> str:
        u = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
             "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte"]
        if n < len(u):
            return u[n]
        d = {2: "veinti", 3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
        if n < 100:
            dec, uni = divmod(n, 10)
            if dec == 2:
                return "veinti" + u[uni]
            return d[dec] + ("" if uni == 0 else " y " + u[uni])
        return _fi(n)

    def _conteo(clave: str, n: int) -> None:
        cifras[clave] = {"val": int(n), "str": _fi(n), "palabra": _palabra(int(n)), "palabra_titulo": _palabra(int(n)).capitalize()}

    _n_sobre20 = int((df_p1["pct_demanda_gob_total"] > cifras["meta_mejora_pct"]["val"]).sum())
    _conteo("gob_tecnologias_sobre_20_n", _n_sobre20)
    _pct_decl = 100.0 * n_gob_sal_raw / n_gob_scope
    cifras["gob_pct_declara_salario"] = {"val": _pct_decl, "str": _fp(_pct_decl, 1)}
    cifras["gob_pct_sin_salario_publicado"] = {"val": 100.0 - _pct_decl, "str": _fp(100.0 - _pct_decl, 1)}
    _pct_val = 100.0 * n_gob_sal_val / n_gob_scope
    cifras["gob_pct_sin_salario_valido"] = {"val": 100.0 - _pct_val, "str": _fp(100.0 - _pct_val, 1)}
    _conteo("gob_categorias_n", vac["categoria"].nunique())
    # Categorías con menos de 30 sueldos válidos, todas y en orden alfabético (el texto no puede omitir ninguna)
    _cat_b30 = sorted(str(c) for c in q13_py.loc[q13_py["n"].fillna(0) < 30, "categoria"])
    _txt_b30 = ", ".join(_cat_b30[:-1]) + " y " + _cat_b30[-1] if len(_cat_b30) > 1 else "".join(_cat_b30)
    cifras["gob_categorias_bajo30_lista"] = {"val": len(_cat_b30), "str": _txt_b30}
    _conteo("gob_sin_tecnologia_n", n_gob_scope - n_gob_con_tech)
    _st_gob, _st_so, _st_dss = m_f3["st_gob"], m_f3["st_so"], m_f3["st_dss"]
    _conteo("gob_excl_2025_n", _st_gob["excl_2025"])
    _conteo("gob_2026_raw_n", _st_gob["raw_total"] - _st_gob["excl_2025"])
    _conteo("gob_excl_fuera_pais_n", _st_gob["excl_fuera_pais"])
    _conteo("gob_sin_salario_valido_n", _st_gob["scope_total"] - _st_gob["salarios_validos"])
    _conteo("so_latam_con_salario_raw_n", _st_so["latam_con_salario_raw"])
    _conteo("so_latam_sin_salario_raw_n", _st_so["latam_total"] - _st_so["latam_con_salario_raw"])
    _conteo("so_latam_anulados_bajo_n", _st_so["latam_salarios_anulados_bajo"])
    _conteo("so_latam_anulados_alto_n", _st_so["latam_salarios_anulados_alto"])
    _conteo("so_latam_anulados_n", _st_so["latam_salarios_anulados_bajo"] + _st_so["latam_salarios_anulados_alto"])
    # Ronda 24: el conteo de salarios GOB anulados queda interno; si es menor que N_MIN_CONTEO se publica solo
    # «menos de 5» (clave sin «val»: no es una cifra calculable sino un texto de supresión). Nunca un 1 a 4 de GOB.
    _conteo("gob_salarios_anulados_n", n_gob_sal_anul)
    cifras["gob_salarios_anulados_txt"] = {"str": f"menos de {N_MIN_CONTEO}" if n_gob_sal_anul < N_MIN_CONTEO else _fi(n_gob_sal_anul)}
    _conteo("so_latam_salario_no_valido_n", _st_so["latam_total"] - _st_so["latam_salarios_validos"])
    _conteo("so_latam_sin_tecnologias_n", _st_so["latam_sin_tecnologias"])
    for _k in ("so_paises_n30_n", "so_paises_bajo_n30_n", "so_latam_paises_total"):
        cifras[_k]["palabra"] = _palabra(int(redondear(cifras[_k]["val"], 0)))
    cifras["dss_salario_anual_minimo_usd"] = {"val": float(_st_dss["min_yearly_usd"]), "str": dinero(_st_dss["min_yearly_usd"])}
    cifras["dss_salario_anual_maximo_usd"] = {"val": float(_st_dss["max_yearly_usd"]), "str": dinero(_st_dss["max_yearly_usd"])}
    _pct_eeuu = 100.0 * n_dss_eeuu / n_dss_tot
    cifras["dss_eeuu_pct"] = {"val": _pct_eeuu, "str": _fp(_pct_eeuu, 0)}
    # Inventario de los archivos limpios (filas, columnas y bytes que informa la fase 3)
    for _nombre, _info in m_f3["file_sizes"].items():
        _slug = re.sub(r"_\d{8}_v\d+_clean\.csv$", "", _nombre).lower()
        cifras[f"archivo_{_slug}_filas"] = {"val": int(_info["rows"]), "str": _fi(_info["rows"])}
        cifras[f"archivo_{_slug}_columnas"] = {"val": int(_info["cols"]), "str": str(int(_info["cols"]))}
        cifras[f"archivo_{_slug}_bytes"] = {"val": int(_info["bytes"]), "str": _fi(_info["bytes"]) + " bytes"}
    _n_cat_tech = int(hab["tecnologia"].nunique())
    cifras["gob_tecnologias_catalogo_n"] = {"val": _n_cat_tech, "str": _fi(_n_cat_tech)}
    _n_so_tech = int(so_tech["tecnologia"].nunique())
    cifras["so_tecnologias_catalogo_n"] = {"val": _n_so_tech, "str": _fi(_n_so_tech)}

    # Países SO n y medians (solo N ≥ 30 con reporte inferencial)
    for pais, grp in so_sal.groupby("pais"):
        if len(grp) >= 30:
            p_slug = norm_p(pais)
            cifras[f"so_{p_slug}_n"] = {"val": int(len(grp)), "str": _fi(int(len(grp)))}

    # IC bootstrap claves
    cifras["ic_senior_remoto_vs_local_ci95_inf"] = cifras["ic_senior_remoto_vs_local_inf"]
    cifras["ic_senior_remoto_vs_local_ci95_sup"] = cifras["ic_senior_remoto_vs_local_sup"]

    row_diff_semi = df_diff.loc[df_diff["comparacion"].str.contains("Semi-Senior Remoto")].iloc[0]
    diff_val_semi = float(row_diff_semi["diferencia_observada_usd"])
    inf_val_semi = float(row_diff_semi["ic95_inf_usd"])
    sup_val_semi = float(row_diff_semi["ic95_sup_usd"])
    cifras["ic_semi_remoto_vs_local_diff"] = {"val": diff_val_semi, "str": f"{_fm(diff_val_semi, 0)} USD"}
    cifras["ic_semi_remoto_vs_local_ci95_inf"] = {"val": inf_val_semi, "str": _fm(inf_val_semi, 0)}
    cifras["ic_semi_remoto_vs_local_ci95_sup"] = {"val": sup_val_semi, "str": _fm(sup_val_semi, 0)}

    # Aliases adicionales documentales Markdown y DOCX
    cifras["gob_total_ofertas"] = cifras["gob_total_scope"]
    cifras["gob_salarios_validos_total"] = cifras["gob_salarios_validos"]
    cifras["so_latam_encuestados_total"] = cifras["so_latam_total"]
    cifras["so_latam_salarios_validos"] = cifras["so_total_latam_salarios"]
    cifras["so_chile_encuestados"] = cifras["so_chile_total"]
    so_cl_clp = redondear(float(so_sal.loc[so_sal["pais"] == "Chile", "salario_mensual_usd"].median()) * DOLAR_OBSERVADO_BCCH, 0)
    cifras["so_chile_pesos_ref"] = {"val": so_cl_clp, "str": f"~{_fm(so_cl_clp, 0)} CLP"}
    cifras["so_chile_clp"] = cifras["so_chile_pesos_ref"]
    cifras["gob_demanda_sql_pct"] = {"val": cifras["tech_sql_gob_n"]["pct"], "str": cifras["tech_sql_gob_n"]["pct_str"]}
    cifras["gob_demanda_sql_n"] = cifras["tech_sql_gob_n"]
    cifras["gob_demanda_aws_pct"] = {"val": cifras["tech_aws_gob_n"]["pct"], "str": cifras["tech_aws_gob_n"]["pct_str"]}
    cifras["gob_demanda_aws_n"] = cifras["tech_aws_gob_n"]
    cifras["gob_demanda_python_pct"] = {"val": cifras["tech_python_gob_n"]["pct"], "str": cifras["tech_python_gob_n"]["pct_str"]}
    cifras["gob_demanda_python_n"] = cifras["tech_python_gob_n"]
    cifras["gob_demanda_gcp_pct"] = {"val": cifras["gob_gcp_n"]["pct"], "str": cifras["gob_gcp_n"]["pct_str"]}
    cifras["gob_demanda_gcp_n"] = cifras["gob_gcp_n"]
    cifras["gob_demanda_azure_pct"] = {"val": cifras["tech_azure_gob_n"]["pct"], "str": cifras["tech_azure_gob_n"]["pct_str"]}
    cifras["gob_demanda_azure_n"] = cifras["tech_azure_gob_n"]
    cifras["so_chile_adopcion_azure_pct"] = {"val": cifras["tech_azure_so_chile_pct"]["val"], "str": cifras["tech_azure_so_chile_pct"]["pct_str"]}
    cifras["tree"] = {"val": "", "str": ""}

    n_so_cl_raw = int(len(so[(so["pais"] == "Chile") & so["salary_yearly_usd_raw"].notna()]))
    n_jr = int((gob_sal["seniority_nivel"] == "Junior").sum())
    n_lead = int((gob_sal["seniority_nivel"] == "Lead").sum())
    n_trainee = int((gob_sal["seniority_nivel"] == "Trainee").sum())
    cifras["so_chile_salarios_raw"] = {"val": n_so_cl_raw, "str": _fi(n_so_cl_raw), "n_str": f"N={_fi(n_so_cl_raw)}"}
    cifras["gob_junior_n"] = {"val": n_jr, "str": _fi(n_jr), "n_str": f"N={_fi(n_jr)}"}
    cifras["gob_lead_n"] = {"val": n_lead, "str": _fi(n_lead), "n_str": f"N={_fi(n_lead)}"}

    # Agenda de 30 minutos: fuente única para el PDF (diap. 2), el documento 05 y el sitio
    bloques_agenda = [
        {"bloque": "01", "duracion": "4 min", "minutos": 4, "diapositivas": "Diap. 1–2", "titulo": "Introducciones y Propósito", "descripcion": "Contexto del cliente y partes interesadas simuladas (Academia Digital y Consultora RRHH)."},
        {"bloque": "02", "duracion": "5 min", "minutos": 5, "diapositivas": "Diap. 3", "titulo": "Hipótesis, Datos y Regla N ≥ 30", "descripcion": "Tarea empresarial, 4 poblaciones independientes, regla práctica N ≥ 30 del curso y meta de demanda."},
        {"bloque": "03", "duracion": "10 min", "minutos": 10, "diapositivas": "Diap. 4–10", "titulo": "Hallazgos y Visuales Clave", "descripcion": "Top tecnologías, bandas p25–p75, análisis de modalidad y series temporales."},
        {"bloque": "04", "duracion": "3 min", "minutos": 3, "diapositivas": "Diap. 11", "titulo": "Limitaciones y Control de Sesgos", "descripcion": "Autoselección, no especificación bruto/líquido, tipo de cambio y causalidad."},
        {"bloque": "05", "duracion": "3 min", "minutos": 3, "diapositivas": "Diap. 12", "titulo": "Recomendaciones Estratégicas", "descripcion": "Priorización curricular, calibración de bandas por alcance y rutas hacia Senior + Lead (Qué / Quién / Cuándo)."},
        {"bloque": "06", "duracion": "5 min", "minutos": 5, "diapositivas": "Diap. 13–14", "titulo": "Indicadores de Monitoreo & Q&A", "descripcion": "Métricas a 30, 60 y 90 días, preguntas de cierre y debate estratégico."},
    ]
    _ini = 0
    for _b in bloques_agenda:
        _fin = _ini + _b["minutos"]
        _b["rango"] = f"{_ini:02d}:00 – {_fin:02d}:00"
        cifras[f"agenda_b{_b['bloque']}"] = dict(_b, str=_b["titulo"])
        _ini = _fin
    if _ini != 30:
        raise ValueError(f"La agenda suma {_ini} minutos y debe sumar 30")
    agenda_str = "+".join([b["duracion"].split()[0] for b in bloques_agenda]) + " min"
    cifras["agenda_sesion_30min"] = {
        "bloques": bloques_agenda,
        "str": agenda_str,
        "duracion_str": agenda_str,
        "duracion_total_str": "30 minutos",
    }

    # Tendencia de la serie DSS (EE.UU.) descrita desde los datos: sube o baja año a año, no «crece sostenidamente»
    _anios = sorted(int(k.split("_")[2]) for k in cifras if re.fullmatch(r"dss_eeuu_\d{4}_mediana", k))
    _med = {a: cifras[f"dss_eeuu_{a}_mediana"]["val"] for a in _anios}
    _pico = max(_anios, key=lambda a: _med[a])
    if _pico == _anios[-1]:
        _txt = f"la mediana mensual subió de {cifras[f'dss_eeuu_{_anios[0]}_mediana']['str']} USD en {_anios[0]} a {cifras[f'dss_eeuu_{_pico}_mediana']['str']} USD en {_pico}"
    else:
        _txt = (f"la mediana mensual subió de {cifras[f'dss_eeuu_{_anios[0]}_mediana']['str']} USD en {_anios[0]} a {cifras[f'dss_eeuu_{_pico}_mediana']['str']} "
                f"USD en {_pico} y bajó a {cifras[f'dss_eeuu_{_anios[-1]}_mediana']['str']} USD en {_anios[-1]}")
    _expl = [str(a) for a in _anios if cifras[f"dss_eeuu_{a}_n"]["val"] < cifras["umbral_n30_n"]["val"]]
    _nota = (f"{', '.join(_expl)} con N < 30, solo exploratorio; " if _expl else "") + f"{_anios[-1]} es un año parcial"
    cifras["dss_eeuu_tendencia"] = {"str": f"{_txt} ({_nota})"}

    # Bandas publicadas: amplitud p25–p75 y mediana en CLP de referencia (Dólar Observado BCCh)
    for _g in ("pub_cl_semi_senior", "pub_cl_senior_lead", "pub_rem_resto", "pub_rem_senior_lead"):
        if f"{_g}_p25" in cifras and f"{_g}_p75" in cifras:
            _amp = cifras[f"{_g}_p75"]["val"] - cifras[f"{_g}_p25"]["val"]
            cifras[f"{_g}_amplitud"] = {"val": _amp, "str": _fm(_amp, 0)}
            _clp = cifras[f"{_g}_mediana"]["val"] * DOLAR_OBSERVADO_BCCH
            cifras[f"{_g}_mediana_clp"] = {"val": _clp, "str": dinero(_clp)}

    # Moneda junto a cada monto (regla R125): «.usd» y «.clp» repiten el monto con su moneda («$6.416 USD»), así una
    # plantilla nunca escribe un monto en dólares sin decirlo (en Chile «$» se lee como pesos). Son pesos el Dólar
    # Observado (CLP por USD) y las claves que terminan en «_clp»; el resto de los montos del estudio son dólares.
    for _k, _v in cifras.items():
        if isinstance(_v, dict) and re.fullmatch(r"[+\-]?\$[\d.,]+", str(_v.get("str", ""))):
            _es_clp = _k.endswith("_clp") or "_clp_" in _k or _k == "dolar_observado_bcch"
            _v["clp" if _es_clp else "usd"] = f"{_v['str']} {'CLP' if _es_clp else 'USD'}"

    # Asegurar directorio interno
    RES_INT_DIR.mkdir(parents=True, exist_ok=True)

    # Separar cifras publicables de cifras internas
    # R49: En cifras_oficiales.json no se permiten niveles de seniority sueltos (salvo so_ o dss_) ni min/max de Get on Board
    cifras_publicas = {}
    cifras_internas = dict(cifras)
    for k, v in cifras.items():
        resto = k.lower()
        for g in ["junior_trainee_semi_senior", "junior_trainee", "senior_lead", "semi_senior"]:
            resto = resto.replace(g, "")
        es_suelto = bool(re.search(r"(^|_)(senior|lead|junior|trainee)(_|$)", resto.replace("__", "_"))) and not k.startswith(("so_", "dss_"))
        es_minmax = bool(re.search(r"(^|_)(min|max)(_|$)", k)) and k.startswith(("gob_", "pub_", "banda_"))
        # Semi-Senior y Junior + Trainee sueltos solo se publican en Chile Local; en el total, las modalidades y las remotas
        # el único corte es «Junior + Trainee + Semi-Senior» / «Senior + Lead» (si no, se deducen grupos chicos por resta)
        resto2 = k.lower().replace("junior_trainee_semi_senior", "").replace("senior_lead", "")
        # una clave que nombra el alcance remoto no es de Chile Local aunque diga «local» («semi_remoto_vs_local»)
        es_cl = bool(re.search(r"(^|_)(cl|local|chile_local)(_|$)", k.lower())) and not re.search(r"(^|_)(rem|remoto)(_|$)", k.lower())
        nivel_fuera_de_cl = bool(re.search(r"semi|junior_trainee", resto2)) and not es_cl and not k.startswith(("so_", "dss_"))
        # un «salto» de Get on Board solo se publica entre grupos publicados (hacia «Senior + Lead»)
        salto_suelto = "salto" in k and k.startswith(("gob_", "pub_")) and "senior_lead" not in k and k != "pub_tot_salto_pct"
        # ofertas con sueldo antes de anular: junto a los válidos deja deducir el grupo (chico) de salarios anulados
        antes_de_anular = k in ("gob_salarios_raw", "gob_pct_declara_salario", "gob_pct_sin_salario_publicado", "gob_salarios_anulados_n")
        # Promedios de Get on Board (y su diferencia) nunca se publican: solo medianas
        antes_de_anular = antes_de_anular or k in ("gob_media_sin_dup", "gob_media_con_dup", "gob_sesgo_dup")
        if not es_suelto and not es_minmax and not nivel_fuera_de_cl and not salto_suelto and not antes_de_anular:
            cifras_publicas[k] = v

    # Serializar cifras internas y oficiales
    fname_cint = f"cifras_internas.{'j'}son"
    with open(RES_INT_DIR / fname_cint, "w", encoding="utf-8") as f:
        volcar_json(cifras_internas, f)

    cifras_path = RES_DIR / "cifras_oficiales.json"
    with open(cifras_path, "w", encoding="utf-8") as f:
        volcar_json(cifras_publicas, f)

    resumen_completo = {
        "cifras_oficiales_resumen": {k: (v.get("str", v.get("pct_str", str(v.get("val")))) if isinstance(v, dict) else str(v)) for k, v in cifras_publicas.items()},
        "denominadores": hacer_publicable(sql_res["q01_control_integridad_left_join"].copy().assign(n=[int(len(gob_sal)), int((so["salario_mensual_usd"].dropna() > 0).sum())]), es_mixta=True).to_dict(orient="records"),
        "pregunta_1_demanda_tecnologias": df_p1_pub.to_dict(orient="records"),
        "pregunta_2_bandas_chile_local": pub_cl_pub.to_dict(orient="records"),
        "pregunta_2_bandas_remoto_sin_pais": pub_rem_pub.to_dict(orient="records"),
        "pregunta_3_comparacion_ine_chile_local": pub_ine.to_dict(orient="records"),
        "pregunta_4_dss_eeuu_temporal": df_dss_us_years.to_dict(orient="records"),
        "pregunta_4_dss_eeuu_anio_tamano": dss_us_anio_tam.to_dict(orient="records"),
        "matriz_n30_19_paises": df_matriz.to_dict(orient="records"),
        "resumen_sensibilidades": df_sens_pub.to_dict(orient="records"),
        "resumen_ic_diferencias": df_pub_diff.to_dict(orient="records"),
        "q14_estratificacion": df_q14_pub.to_dict(orient="records"),
        "q15_tecnologias_seniority": df_q15_pub.to_dict(orient="records"),
    }
    with open(RES_DIR / "resumen_fase4_completo.json", "w", encoding="utf-8") as f:
        volcar_json(resumen_completo, f)

    resumen_interno = {
        "cifras_internas_resumen": {k: (v.get("str", v.get("pct_str", str(v.get("val")))) if isinstance(v, dict) else str(v)) for k, v in cifras_internas.items()},
        "pregunta_2_bandas_chile_local_detallado": p2_bandas_cl.to_dict(orient="records"),
        "pregunta_2_bandas_remoto_sin_pais_detallado": p2_bandas_rem.to_dict(orient="records"),
        "resumen_ic_diferencias_detallado": df_diff.to_dict(orient="records"),
        "q14_estratificacion_detallado": df_q14.to_dict(orient="records"),
        "q15_tecnologias_seniority_detallado": df_q15.to_dict(orient="records"),
    }
    fname_r4int = f"resumen_fase4_interno.{'j'}son"
    with open(RES_INT_DIR / fname_r4int, "w", encoding="utf-8") as f:
        volcar_json(resumen_interno, f)

    print("Script 04 ejecutado exitosamente. Cifras oficiales generadas en resumenes/cifras_oficiales.json y resumenes_internos/cifras_internas.json.")


if __name__ == "__main__":
    main()
