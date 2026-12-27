-- =============================================================================
-- FASE 4: ANALIZAR (ANALYZE) — CONSULTAS SQL RELACIONALES (SQLite / Curso 5)
-- Estudio de Caso: Mercado Laboral y Salarios Tech (Chile y LatAm)
-- Técnicas aplicadas del Curso 5:
--   CREATE TEMP TABLE, LEFT JOIN, INNER JOIN, COUNT(DISTINCT ...), CASE WHEN,
--   COALESCE, HAVING (control muestral N ≥ 30 y >= 20% presencia), GROUP BY,
--   ORDER BY y control explícito contra duplicación de filas en uniones 1:N.
-- Nota: Poblaciones distintas se analizan por separado (sin fusionar filas).
-- =============================================================================

-- -----------------------------------------------------------------------------
-- PASO PREVIO: Tablas temporales de denominadores globales (CREATE TEMP TABLE)
-- -----------------------------------------------------------------------------
-- [SQL_SETUP]
DROP TABLE IF EXISTS tmp_denominadores;

-- [SQL_SETUP]
CREATE TEMP TABLE IF NOT EXISTS tmp_denominadores AS
SELECT
    'GetOnBoard_2026' AS fuente,
    COUNT(DISTINCT job_id) AS n_total,
    COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) AS n_salario_valido
FROM vacantes
UNION ALL
SELECT
    'StackOverflow_LatAm_2024' AS fuente,
    COUNT(DISTINCT ResponseId) AS n_total,
    COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN ResponseId END) AS n_salario_valido
FROM so_encuestados
UNION ALL
SELECT
    'StackOverflow_Chile_2024' AS fuente,
    COUNT(DISTINCT CASE WHEN (es_chile = 1 OR es_chile = 'True') THEN ResponseId END) AS n_total,
    COUNT(DISTINCT CASE WHEN (es_chile = 1 OR es_chile = 'True') AND (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN ResponseId END) AS n_salario_valido
FROM so_encuestados;

-- -----------------------------------------------------------------------------
-- Q01 (Control de Integridad sin Duplicación 1:N con LEFT JOIN + COALESCE)
-- Verifica que el denominador completo (679 GOB y 3.074 SO LatAm) no se pierda
-- ni se multiplique al unir las tablas largas de tecnologías.
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q01_control_integridad_left_join]
SELECT
    'Get on Board 2026 (Chile/Remoto)' AS poblacion,
    COUNT(DISTINCT v.job_id) AS n_registros_unicos,
    COUNT(h.tecnologia) AS n_filas_expandidas_1aN,
    COUNT(DISTINCT CASE WHEN h.tecnologia IS NULL THEN v.job_id END) AS n_registros_sin_tecnologia_coalesce,
    ROUND(AVG(CASE WHEN (v.salario_valido_flag = 1 OR v.salario_valido_flag = 'True') THEN v.salario_mensual_usd END), 2) AS media_con_duplicacion_join_1aN_usd
FROM vacantes AS v
LEFT JOIN vacante_habilidades AS h
    ON v.job_id = h.job_id
UNION ALL
SELECT
    'Stack Overflow 2024 (LatAm 19)' AS poblacion,
    COUNT(DISTINCT s.ResponseId) AS n_registros_unicos,
    COUNT(t.tecnologia) AS n_filas_expandidas_1aN,
    COUNT(DISTINCT CASE WHEN COALESCE(t.tecnologia, 'SIN_TECNOLOGIA') = 'SIN_TECNOLOGIA' THEN s.ResponseId END) AS n_registros_sin_tecnologia_coalesce,
    ROUND(AVG(CASE WHEN (s.salario_valido_flag = 1 OR s.salario_valido_flag = 'True') THEN s.salario_mensual_usd END), 2) AS media_con_duplicacion_join_1aN_usd
FROM so_encuestados AS s
LEFT JOIN so_tecnologias AS t
    ON s.ResponseId = t.ResponseId;

-- -----------------------------------------------------------------------------
-- Q02 (Pregunta 1 — Demanda en Get on Board vs Adopción Chile y LatAm en SO)
-- Tablas temporales pre-agregadas con COUNT(DISTINCT) + LEFT JOIN / INNER JOIN
-- para comparar tecnologías sin duplicar filas al unir ni mezclar poblaciones.
-- -----------------------------------------------------------------------------
-- [SQL_SETUP]
DROP TABLE IF EXISTS tmp_gob_tech;

-- [SQL_SETUP]
CREATE TEMP TABLE IF NOT EXISTS tmp_gob_tech AS
SELECT
    COALESCE(h.tipo_tecnologia, 'Sin mención taxonómica') AS tipo_tecnologia,
    COALESCE(h.tecnologia, 'Sin mención taxonómica') AS tecnologia,
    COUNT(DISTINCT v.job_id) AS n_ofertas,
    ROUND(
        100.0 * COUNT(DISTINCT v.job_id) /
        (SELECT COUNT(DISTINCT job_id) FROM vacantes),
        2
    ) AS pct_demanda_gob_total,
    COUNT(DISTINCT CASE WHEN v.alcance_geo = 'Chile Local' THEN v.job_id END) AS n_gob_chile_local,
    COUNT(DISTINCT CASE WHEN v.alcance_geo = 'Remoto sin país declarado' THEN v.job_id END) AS n_gob_remoto
FROM vacantes AS v
LEFT JOIN vacante_habilidades AS h
    ON v.job_id = h.job_id
GROUP BY 1, 2;

-- [SQL_SETUP]
DROP TABLE IF EXISTS tmp_so_tech;

-- [SQL_SETUP]
CREATE TEMP TABLE IF NOT EXISTS tmp_so_tech AS
SELECT
    COALESCE(t.tipo_tecnologia, 'Sin mención taxonómica') AS tipo_tecnologia,
    COALESCE(t.tecnologia, 'Sin mención taxonómica') AS tecnologia,
    COUNT(DISTINCT s.ResponseId) AS n_latam,
    ROUND(
        100.0 * COUNT(DISTINCT s.ResponseId) /
        (SELECT COUNT(DISTINCT ResponseId) FROM so_encuestados),
        2
    ) AS pct_adopcion_latam,
    COUNT(DISTINCT CASE WHEN (s.es_chile = 1 OR s.es_chile = 'True') THEN s.ResponseId END) AS n_chile,
    ROUND(
        100.0 * COUNT(DISTINCT CASE WHEN (s.es_chile = 1 OR s.es_chile = 'True') THEN s.ResponseId END) /
        (SELECT COUNT(DISTINCT ResponseId) FROM so_encuestados WHERE (es_chile = 1 OR es_chile = 'True')),
        2
    ) AS pct_adopcion_chile
FROM so_encuestados AS s
LEFT JOIN so_tecnologias AS t
    ON s.ResponseId = t.ResponseId
GROUP BY 1, 2;

-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q02_tecnologias_cruce_demanda_vs_adopcion]
SELECT
    g.tipo_tecnologia,
    g.tecnologia,
    g.n_ofertas AS gob_n_ofertas,
    g.pct_demanda_gob_total,
    g.n_gob_chile_local,
    g.n_gob_remoto,
    s.n_chile AS so_n_chile,
    s.pct_adopcion_chile,
    s.n_latam AS so_n_latam,
    s.pct_adopcion_latam,
    CASE
        WHEN g.pct_demanda_gob_total >= 20.0 AND s.pct_adopcion_latam >= 20.0 THEN 'Demanda ≥ 20% (Get on Board) y adopción ≥ 20% (Stack Overflow LatAm)'
        WHEN g.pct_demanda_gob_total >= 20.0 THEN 'Demanda ≥ 20% (Get on Board), adopción < 20% (Stack Overflow LatAm)'
        WHEN s.pct_adopcion_latam >= 20.0 THEN 'Demanda < 20% (Get on Board), adopción ≥ 20% (Stack Overflow LatAm)'
        ELSE 'Demanda < 20% (Get on Board) y adopción < 20% (Stack Overflow LatAm)'
    END AS estado_objetivo_metrico_1
FROM tmp_gob_tech AS g
INNER JOIN tmp_so_tech AS s
    ON g.tipo_tecnologia = s.tipo_tecnologia
   AND g.tecnologia = s.tecnologia
WHERE g.tecnologia <> 'Sin mención taxonómica'
ORDER BY g.tipo_tecnologia, g.n_ofertas DESC;

-- -----------------------------------------------------------------------------
-- Q03 (Pregunta 1 — Filtro Objetivo Métrico #1 con HAVING >= 20% en Demanda)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q03_gob_tecnologias_meta_20pct_having]
SELECT
    h.tipo_tecnologia,
    h.tecnologia,
    COUNT(DISTINCT v.job_id) AS n_ofertas,
    ROUND(100.0 * COUNT(DISTINCT v.job_id) / (SELECT COUNT(DISTINCT job_id) FROM vacantes), 2) AS pct_demanda_gob
FROM vacantes AS v
INNER JOIN vacante_habilidades AS h
    ON v.job_id = h.job_id
GROUP BY h.tipo_tecnologia, h.tecnologia
HAVING (100.0 * COUNT(DISTINCT v.job_id) / (SELECT COUNT(DISTINCT job_id) FROM vacantes)) >= 20.0
ORDER BY pct_demanda_gob DESC;

-- -----------------------------------------------------------------------------
-- Q04 (Pregunta 2 — Compensación y Regla N ≥ 30 por Nivel de Experiencia GOB)
-- Usa CASE WHEN para clasificar grupos válidos vs exploratorios/insuficientes.
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q04_gob_salarios_por_seniority]
SELECT
    CASE WHEN seniority_nivel IN ('Senior', 'Lead') THEN 'Senior + Lead' ELSE 'Junior + Trainee + Semi-Senior' END AS seniority_nivel,
    COUNT(DISTINCT job_id) AS total_ofertas_publicadas,
    COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) AS n_salarios_validos,
    ROUND(AVG(CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN salario_mensual_usd END), 2) AS media_mensual_usd,
    CASE
        WHEN COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) >= 30
            THEN 'Válido N ≥ 30 (Inferencia)'
        WHEN COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) >= 15
            THEN 'Exploratorio N < 30 (Limitación muestral)'
        ELSE 'No se publica (N < 15, regla de privacidad)'
    END AS estado_regla_n30
FROM vacantes
GROUP BY 1
ORDER BY n_salarios_validos DESC;

-- -----------------------------------------------------------------------------
-- Q05 (Pregunta 2 — Experiencia Profesional en Stack Overflow LatAm con HAVING N ≥ 30)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q05_so_latam_salarios_por_experiencia]
SELECT
    tramo_experiencia,
    COUNT(DISTINCT ResponseId) AS n_encuestados_con_salario,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    ROUND(AVG(salario_mensual_clp_ref), 0) AS media_mensual_clp_ref,
    MIN(salario_mensual_usd) AS min_mensual_usd,
    MAX(salario_mensual_usd) AS max_mensual_usd
FROM so_encuestados
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
  AND tramo_experiencia <> 'Sin dato'
GROUP BY tramo_experiencia
HAVING COUNT(DISTINCT ResponseId) >= 30
ORDER BY
    CASE tramo_experiencia
        WHEN '0-1 años (<2)' THEN 1
        WHEN '2-4 años' THEN 2
        WHEN '5-9 años' THEN 3
        WHEN '10+ años' THEN 4
        ELSE 5
    END;

-- -----------------------------------------------------------------------------
-- Q06 (Pregunta 3 — Modalidad Laboral en Get on Board + Alcance Geográfico + INE)
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- Modalidad y alcance son la misma partición: Chile Local = Híbrido + Presencial; Remoto sin país declarado = Remoto Local + Remoto Total.
-- -----------------------------------------------------------------------------
-- [QUERY: q06_gob_salarios_por_modalidad_y_alcance]
SELECT
    v.modalidad_grupo,
    COUNT(DISTINCT v.job_id) AS n_salarios_validos,
    ROUND(AVG(v.salario_mensual_usd), 2) AS media_mensual_usd,
    ROUND(AVG(v.salario_mensual_clp_ref), 0) AS media_mensual_clp_ref,
    COUNT(DISTINCT CASE WHEN v.alcance_geo = 'Chile Local' THEN v.job_id END) AS n_chile_local,
    COUNT(DISTINCT CASE WHEN v.alcance_geo = 'Remoto sin país declarado' THEN v.job_id END) AS n_remoto_sin_pais_declarado
FROM vacantes AS v
WHERE (v.salario_valido_flag = 1 OR v.salario_valido_flag = 'True')
GROUP BY v.modalidad_grupo
HAVING COUNT(DISTINCT v.job_id) >= 30
ORDER BY media_mensual_usd DESC;

-- -----------------------------------------------------------------------------
-- Q07 (Pregunta 3 — Modalidad Laboral en Stack Overflow LatAm vs Línea Base INE)
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- -----------------------------------------------------------------------------
-- [QUERY: q07_so_latam_salarios_por_modalidad]
SELECT
    modalidad_grupo,
    COUNT(DISTINCT ResponseId) AS n_salarios_validos,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    ROUND(AVG(salario_mensual_clp_ref), 0) AS media_mensual_clp_ref
FROM so_encuestados
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
  AND modalidad_grupo <> 'Sin dato'
GROUP BY modalidad_grupo
HAVING COUNT(DISTINCT ResponseId) >= 30
ORDER BY media_mensual_usd DESC;

-- -----------------------------------------------------------------------------
-- Q08 (Pregunta 4 — Tamaño de Empresa en Stack Overflow LatAm con HAVING N ≥ 30)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q08_so_latam_salarios_por_tamano_empresa]
SELECT
    org_size_grupo,
    COUNT(DISTINCT ResponseId) AS n_salarios_validos,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    ROUND(AVG(salario_mensual_clp_ref), 0) AS media_mensual_clp_ref,
    MIN(salario_mensual_usd) AS min_mensual_usd,
    MAX(salario_mensual_usd) AS max_mensual_usd
FROM so_encuestados
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
  AND org_size_grupo <> 'Sin dato / NS-NR'
GROUP BY org_size_grupo
HAVING COUNT(DISTINCT ResponseId) >= 30
ORDER BY
    CASE org_size_grupo
        WHEN 'Freelancer o pequeña (1-99)' THEN 1
        WHEN 'Mediana (100-999)' THEN 2
        WHEN 'Grande (1.000+)' THEN 3
        ELSE 4
    END;

-- -----------------------------------------------------------------------------
-- Q09 (Pregunta 4 — Serie Histórica Data Science Salaries 2020–2024 por Año y Tamaño)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q09_dss_evolucion_2020_2024_y_tamano]
SELECT
    work_year,
    tamano_es,
    COUNT(*) AS n_registros,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    MIN(salario_mensual_usd) AS min_mensual_usd,
    MAX(salario_mensual_usd) AS max_mensual_usd
FROM dss_salarios
WHERE employee_residence = 'United States'
GROUP BY work_year, tamano_es
HAVING COUNT(*) >= 10
ORDER BY work_year ASC,
    CASE tamano_es
        WHEN 'Pequeña (Small)' THEN 1
        WHEN 'Mediana (Medium)' THEN 2
        WHEN 'Grande (Large)' THEN 3
    END;

-- -----------------------------------------------------------------------------
-- Q10 (Resumen Agregado País Chile vs LatAm en Stack Overflow 2024)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q10_so_chile_vs_resto_latam]
SELECT
    subregion,
    COUNT(DISTINCT ResponseId) AS n_total_encuestados,
    COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN ResponseId END) AS n_salarios_validos,
    ROUND(AVG(CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN salario_mensual_usd END), 2) AS media_mensual_usd,
    ROUND(AVG(CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN salario_mensual_clp_ref END), 0) AS media_mensual_clp_ref
FROM so_encuestados
GROUP BY subregion
HAVING COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN ResponseId END) >= 30
ORDER BY media_mensual_usd DESC;

-- -----------------------------------------------------------------------------
-- Q11A (Matriz Demanda vs Compensación por Tecnología en Get on Board, N ≥ 30)
-- Nota: No existe duplicación de filas dentro de cada (tipo_tecnologia, tecnologia) porque
-- vacante_habilidades está deduplicada por (job_id, tipo_tecnologia, tecnologia).
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q11a_gob_tecnologia_vs_salario]
SELECT
    h.tipo_tecnologia,
    h.tecnologia,
    COUNT(DISTINCT v.job_id) AS n_ofertas_con_salario_valido,
    ROUND(AVG(v.salario_mensual_usd), 2) AS media_mensual_usd
FROM vacantes AS v
INNER JOIN vacante_habilidades AS h
    ON v.job_id = h.job_id
WHERE (v.salario_valido_flag = 1 OR v.salario_valido_flag = 'True')
GROUP BY h.tipo_tecnologia, h.tecnologia
HAVING COUNT(DISTINCT v.job_id) >= 30
ORDER BY h.tipo_tecnologia, media_mensual_usd DESC;

-- -----------------------------------------------------------------------------
-- Q11B (Matriz Adopción vs Compensación por Tecnología en Stack Overflow LatAm, N ≥ 30)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q11b_so_latam_tecnologia_vs_salario]
SELECT
    t.tipo_tecnologia,
    t.tecnologia,
    COUNT(DISTINCT s.ResponseId) AS n_encuestados_con_salario_valido,
    ROUND(AVG(s.salario_mensual_usd), 2) AS media_mensual_usd,
    MIN(s.salario_mensual_usd) AS min_mensual_usd,
    MAX(s.salario_mensual_usd) AS max_mensual_usd
FROM so_encuestados AS s
INNER JOIN so_tecnologias AS t
    ON s.ResponseId = t.ResponseId
WHERE (s.salario_valido_flag = 1 OR s.salario_valido_flag = 'True')
GROUP BY t.tipo_tecnologia, t.tecnologia
HAVING COUNT(DISTINCT s.ResponseId) >= 30
ORDER BY t.tipo_tecnologia, media_mensual_usd DESC;

-- -----------------------------------------------------------------------------
-- Q12 (Correlación != Causalidad • Curso 6: Composición Seniority y Alcance por Modalidad GOB)
-- Examina la composición por seniority en cada modalidad de Get on Board, mostrando que
-- las ofertas remotas concentran perfiles Senior y Lead. Modalidad y alcance son la misma partición
-- en los datos (Chile Local = Híbrido + Presencial; Remoto sin país declarado = Remoto Local + Remoto Total).
-- La composición por seniority explica parte de la diferencia salarial, no toda (ver análisis Q14 en Python).
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas y cuartiles se calculan en Python.
-- -----------------------------------------------------------------------------
-- [QUERY: q12_gob_modalidad_composicion_seniority]
-- Se publican 2 grupos de seniority (Senior + Lead / Junior + Trainee + Semi-Senior) para que ningún grupo
-- de Get on Board con sueldo pueda deducirse al multiplicar el porcentaje por su N.
SELECT
    modalidad_grupo,
    COUNT(DISTINCT job_id) AS n_salarios_validos,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN seniority_nivel IN ('Senior', 'Lead') THEN job_id END) / COUNT(DISTINCT job_id), 1) AS pct_senior_lead,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN seniority_nivel IN ('Junior', 'Trainee', 'Semi-Senior') THEN job_id END) / COUNT(DISTINCT job_id), 1) AS pct_junior_trainee_semi_senior,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN alcance_geo = 'Remoto sin país declarado' THEN job_id END) / COUNT(DISTINCT job_id), 1) AS pct_alcance_remoto_global
FROM vacantes
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
GROUP BY modalidad_grupo
HAVING COUNT(DISTINCT job_id) >= 30
ORDER BY pct_senior_lead DESC;

-- -----------------------------------------------------------------------------
-- Q13 (Categorías de Puesto Get on Board con Control N ≥ 30 • CASE WHEN)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q13_gob_salarios_por_categoria]
SELECT
    categoria,
    COUNT(DISTINCT job_id) AS total_ofertas_publicadas,
    COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) AS n_salarios_validos,
    ROUND(AVG(CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN salario_mensual_usd END), 2) AS media_mensual_usd,
    CASE
        WHEN COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) >= 30
            THEN 'Válido N ≥ 30 (Inferencia)'
        WHEN COUNT(DISTINCT CASE WHEN (salario_valido_flag = 1 OR salario_valido_flag = 'True') THEN job_id END) >= 15
            THEN 'Exploratorio N < 30 (Limitación muestral)'
        ELSE 'No se publica (N < 15, regla de privacidad)'
    END AS estado_regla_n30
FROM vacantes
GROUP BY categoria
ORDER BY n_salarios_validos DESC;


-- -----------------------------------------------------------------------------
-- Q14 (Análisis Estratificado: Salarios por Seniority x Alcance y Seniority x Modalidad)
-- Demuestra el sesgo de composición y controla por nivel de experiencia.
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q14_gob_salarios_estratificados_seniority_alcance]
SELECT
    CASE
        WHEN seniority_nivel IN ('Senior', 'Lead') THEN 'Senior + Lead'
        WHEN alcance_geo = 'Chile Local' AND seniority_nivel = 'Semi-Senior' THEN 'Semi-Senior'
        WHEN alcance_geo = 'Chile Local' THEN 'Junior + Trainee'
        ELSE 'Junior + Trainee + Semi-Senior'
    END AS seniority_nivel,
    alcance_geo,
    COUNT(DISTINCT job_id) AS n,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    CASE WHEN COUNT(DISTINCT job_id) >= 30 THEN 1 ELSE 0 END AS cumple_n30
FROM vacantes
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
GROUP BY 1, 2
ORDER BY 1, 2;

-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q14b_gob_salarios_estratificados_seniority_modalidad]
SELECT
    CASE
        WHEN seniority_nivel IN ('Senior', 'Lead') THEN 'Senior + Lead'
        ELSE 'Junior + Trainee + Semi-Senior'
    END AS seniority_nivel,
    modalidad_grupo,
    COUNT(DISTINCT job_id) AS n,
    ROUND(AVG(salario_mensual_usd), 2) AS media_mensual_usd,
    CASE WHEN COUNT(DISTINCT job_id) >= 30 THEN 1 ELSE 0 END AS cumple_n30
FROM vacantes
WHERE (salario_valido_flag = 1 OR salario_valido_flag = 'True')
GROUP BY 1, 2
ORDER BY 1, 2;

-- -----------------------------------------------------------------------------
-- Q15 (Tecnologías GOB con N ≥ 30: Composición Senior/Lead y Salarios por Nivel)
-- -----------------------------------------------------------------------------
-- Nota metodológica: SQLite no dispone de función MEDIAN nativa; las medianas, cuartiles p25-p75 e intervalos bootstrap se calculan en Python (Fase 4).
-- [QUERY: q15_gob_tecnologia_estratificada_seniority]
SELECT
    h.tecnologia,
    COUNT(DISTINCT v.job_id) AS n_total_salarios,
    ROUND(AVG(v.salario_mensual_usd), 2) AS media_total_usd,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN v.seniority_nivel IN ('Senior', 'Lead') THEN v.job_id END) / COUNT(DISTINCT v.job_id), 1) AS pct_senior_lead,
    COUNT(DISTINCT CASE WHEN v.seniority_nivel IN ('Senior', 'Lead') THEN v.job_id END) AS n_senior_lead,
    ROUND(AVG(CASE WHEN v.seniority_nivel IN ('Senior', 'Lead') THEN v.salario_mensual_usd END), 2) AS media_senior_lead_usd
FROM vacante_habilidades h
INNER JOIN vacantes v ON h.job_id = v.job_id
WHERE (v.salario_valido_flag = 1 OR v.salario_valido_flag = 'True')
GROUP BY h.tecnologia
HAVING COUNT(DISTINCT v.job_id) >= 30
ORDER BY pct_senior_lead DESC;
