# Mercado Laboral y Salarios en Tecnología en Chile y Latinoamérica (2024–2026)

*Caso de estudio con cliente y partes interesadas simulados (ejercicio académico)*

🏷️ **Versión del estudio:** v1.21.8 (2026-12-26) • [Registro de cambios](CHANGELOG.md)

🌐 **Sitio Web Oficial (GitHub Pages):** [https://jmryanez.github.io/mercado-tech-chile-latam-2026/](https://jmryanez.github.io/mercado-tech-chile-latam-2026/)  
📁 **Repositorio en GitHub:** [https://github.com/jmryanez/mercado-tech-chile-latam-2026](https://github.com/jmryanez/mercado-tech-chile-latam-2026)  
👤 **Autor:** Manuel Yáñez Orellana • **Rótulo profesional:** Analista de Datos  
🎓 **Credencial:** Certificado Profesional de Análisis de Datos de Google (Google Data Analytics Professional Certificate), Google / Coursera, noviembre 2026 • [https://www.credly.com/users/manuel-yanez](https://www.credly.com/users/manuel-yanez)  
🏢 **Patrocinadores simulados:** Consultora de Recursos Humanos Tech & Academia de Formación Digital (Chile)  
📊 **Estado de entregables externos:**  
- Tablero en Tableau Public: [Mercado Tech Chile y LatAm 2024-2026](https://public.tableau.com/app/profile/manuel.y.ez/viz/MercadoTechChileyLatAm2024-2026/1_Brechadehabilidadesysalarios) (pestaña 1, «Brecha de habilidades y salarios»; pestaña 2, [«Experiencia, modalidad y mapa LatAm»](https://public.tableau.com/app/profile/manuel.y.ez/viz/MercadoTechChileyLatAm2024-2026/2_ExperienciamodalidadymapaLatAm))  
- Cuaderno y dataset en Kaggle: [cuaderno](https://www.kaggle.com/code/manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026-analisis) y [dataset agregado](https://www.kaggle.com/datasets/manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026)  

---

## Síntesis Ejecutiva

Este proyecto investiga qué tecnologías concentran la demanda en las ofertas vigentes de Get on Board para Chile Local y remotas sin país declarado (**Get on Board API v0**, corte 2026-11-10, zona America/Santiago, N=679 ofertas / N=235 salarios válidos) frente a la adopción técnica declarada en Chile y Latinoamérica (**Stack Overflow Developer Survey 2024**, 19 países, N=3.074 encuestados / N=1.341 salarios válidos; Chile N=133 / N=46 salarios), contextualizadas contra la serie internacional **Data Science Salaries 2020–2024** (N=6.599 registros en total; N=5.305 residentes en EE.UU.) y la línea base nacional chilena **INE ESI 2025** ($680.000 CLP/mes mediana = $701 USD al Dólar Observado BCCh de $969,80 CLP/USD al 2026-11-10; media $962.945 CLP = $993 USD).

**Datos de Get on Board:** las ofertas vienen de la API pública de [Get on Board](https://www.getonbrd.com) (corte 2026-11-10). Sus términos no permiten publicar esas ofertas como dataset, así que este repositorio publica solo estadísticas agregadas (este README, el sitio, el [dataset agregado en Kaggle](https://www.kaggle.com/datasets/manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026) y el tablero de Tableau Public). El archivo original de la descarga se conserva fuera del repositorio y se puede verificar con su huella sha256, publicada en DATA_LICENSES.md; el script `02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py` muestra cómo se descargó y repite la descarga con las ofertas vigentes del día en que se ejecuta.

Las 4 poblaciones se analizan **de forma estrictamente separada** (sin promediar ni fusionar registros entre encuestas y bolsas de empleo) y bajo control de tamaño muestral **N ≥ 30** (**Curso 4, Módulo 1**).

---

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [Data Science Salaries 2024 (Kaggle)](https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) (Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0) • [INE, ESI 2025](https://www.ine.gob.cl/) (Instituto Nacional de Estadísticas de Chile) • [Banco Central de Chile, Dólar Observado](https://www.bcentral.cl/) (serie oficial al 2026-11-10).*

## Conclusiones Estratégicas del Negocio (Fase 6 • Actuar)

### 1. Demanda vs. Adopción Tecnológica (P1)
Tres tecnologías superan el 20% de las ofertas en Get on Board: SQL (32,84%, N=223), AWS (30,04%, N=204) y Python (28,42%, N=193). En plataformas Cloud, solo AWS supera el umbral del 20%, mientras que Google Cloud (17,23%, N=117) y Microsoft Azure (17,08%, N=116) se sitúan por debajo del umbral estratégico. Azure se muestra lado a lado: 17,08% de las ofertas de Get on Board y 15,04% de uso en Chile según Stack Overflow (±6,1 pp); son poblaciones distintas y sus porcentajes no se restan. La adopción de Stack Overflow se calcula sobre todos los encuestados (3.074 en LatAm y 133 en Chile), incluidos los 72 de LatAm que no marcaron tecnologías.

![Demanda vs Adopción Top 3](05_Fase_Compartir_Share/visualizaciones/01_demanda_vs_adopcion_p1.png)

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### 2. Progresión Salarial y Bandas de Seniority (P2)
Bajo la regla única de publicación, las ofertas de Get on Board se presentan consolidadas en perfiles agrupados: en Chile Local, la mediana salarial es $2.250 USD en Semi-Senior (N=65, p25 $2.000 USD, p75 $2.500 USD) y $2.825 USD en Senior + Lead (N=58, p25 $2.200 USD, p75 $3.750 USD), representando un salto de +25,6% en mediana. En el conjunto total de Get on Board (Chile + remotas sin país declarado), la mediana para los perfiles iniciales (Junior + Trainee + Semi-Senior) es $2.100 USD (N=115) y para Senior + Lead es $3.375 USD (N=120), con un incremento de +60,7%. En Stack Overflow Chile agregado (N=46), la mediana es $3.064 USD (~$2.971.026 CLP). En Stack Overflow LatAm, entre tramos consecutivos de años de experiencia, el mayor salto porcentual de la mediana ocurre de 0-1 años a 2-4 años (+133,3%).

![Bandas Salariales por Seniority](05_Fase_Compartir_Share/visualizaciones/04_bandas_salariales_experiencia_p2.png)

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [Banco Central de Chile, Dólar Observado](https://www.bcentral.cl/) (serie oficial al 2026-11-10).*

### 3. Modalidad Laboral, Alcance y Comparación INE (P3)
Medianas mensuales por modalidad en Get on Board: Presencial $2.250 USD (N=34), Híbrido $2.300 USD (N=103), Remoto Local $3.750 USD (N=45) y Remoto Total $2.600 USD (N=53). La mayor proporción de cargos Senior o Lead en remoto no explica toda la diferencia: dentro del grupo Senior + Lead, las ofertas remotas sin país declarado superan a Chile Local en una diferencia observada de +$975 USD (IC 95%: [$500 USD, $1.600 USD], concluyente). Modalidad y alcance no se pueden separar con estos datos, y no se sabe si las ofertas remotas admiten residentes en Chile. Frente a la mediana nacional del INE ESI 2025 ($680.000 CLP / $701 USD, convertida al Dólar Observado del Banco Central de Chile de $969,80 CLP/USD al 2026-11-10), los cargos Semi-Senior en Chile Local ($2.250 USD mediana) representan 3,21x la mediana del INE (+220,9% sobre ella).

![Modalidades vs INE y Causalidad](05_Fase_Compartir_Share/visualizaciones/05_modalidades_vs_ine_y_causalidad_p3_q12.png)

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [INE, ESI 2025](https://www.ine.gob.cl/) (Instituto Nacional de Estadísticas de Chile) • [Banco Central de Chile, Dólar Observado](https://www.bcentral.cl/) (serie oficial al 2026-11-10).*

### 4. Posicionamiento Regional y Serie Temporal (P4)
En Latinoamérica (Stack Overflow 2024, N ≥ 30), Uruguay registra la mayor mediana muestral ($6.416 USD, N=36). Chile ($3.064 USD, N=46) no muestra diferencias concluyentes frente a Argentina ($2.958 USD, N=124), México ($2.633 USD, N=164) y Colombia ($2.500 USD, N=83) (todos los intervalos de confianza bootstrap del 95% de las diferencias con Chile incluyen el 0). Brasil registra $2.020 USD (N=673) y Venezuela $1.000 USD (N=33). Por tamaño de empresa (Stack Overflow LatAm), la mediana mensual es $1.799 USD en freelancers y empresas pequeñas (1-99 empleados) (N=622), $2.424 USD en empresas medianas (100-999 empleados) (N=342) y $2.785 USD en empresas grandes (1.000+ empleados) (N=343); es una asociación descriptiva, no un efecto calculado del tamaño. En Data Science Salaries (residentes en EE.UU.), la mediana pasó de $9.917 USD en 2020 (N=28 < 30) a $12.500 USD en 2023 (N=3.854) y $11.673 USD en 2024 (N=506).

![Posicionamiento Regional LatAm](05_Fase_Compartir_Share/visualizaciones/06_paises_latam_y_tamano_empresa_p4.png)
![Evolución Temporal DSS EE.UU.](05_Fase_Compartir_Share/visualizaciones/07_evolucion_dss_2020_2024_p4.png)

*Fuentes: [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [Data Science Salaries 2024 (Kaggle)](https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) (Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0).*

### 5. Matriz Volumen vs. Compensación y Efecto Cloud (Q11)
Al cruzar volumen de demanda con salarios en el grupo Senior + Lead de Get on Board, las vacantes que solicitan plataformas Cloud presentan una diferencia observada de +$625 USD frente a vacantes sin Cloud (IC 95%: [$0 USD, $1.100 USD], no concluyente, en el límite (el intervalo toca el 0)). El intervalo de confianza bootstrap del 95% incluye el 0, por lo que la diferencia no resulta concluyente al controlar por seniority.

![Matriz Volumen vs Salario](05_Fase_Compartir_Share/visualizaciones/02_matriz_volumen_vs_salario_q11.png)

---

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

## Tabla de Recomendaciones Estratégicas (Fase 6 • Actuar)

A partir de los hallazgos con N ≥ 30, se establece la siguiente matriz de implementación Qué / Quién / Cuándo / KPI:

| # | Qué hay que hacer (Acción concreta) | Quién debería hacerlo | Cuándo (Plazo) | Indicador Clave de Rendimiento (KPI) |
|---|---|---|---|---|
| **1** | Alinear currículo formativo a las tres tecnologías líderes (SQL, AWS, Python) con electivos en cloud computing. | Academia de formación digital | Mes 1 (30 Días) | Porcentaje de cobertura de tecnologías top en sílabos (meta: ≥ 80% sobre las tres tecnologías ≥ 20%). |
| **2** | Calibrar bandas salariales diferenciando explícitamente entre vacantes de Chile Local y Remoto sin país declarado. | Consultora de RRHH tech | Mes 2 (60 Días) | Tasa de ofertas con salario publicado clasificadas por alcance local vs remoto (meta: 100%). |
| **3** | Diseñar rutas de transición y nivelación técnica hacia perfiles Senior + Lead con foco en diseño de sistemas y arquitectura cloud. | Academia y Consultora en conjunto | Mes 3 (90 Días) | Brecha observada entre tramos Semi-Senior y Senior + Lead (línea base: +25,6% en Chile Local; meta: volver a medirla a los 90 días con N ≥ 30 en ambos tramos). |

---

## Estructura del Repositorio

```text
├── 01_Fase_Preguntar_Ask/ (2 elementos)
│   ├── 01_Alcance_del_Trabajo_SOW.docx (42,5 KB)
│   └── 01_Declaracion_Tarea_Empresarial.docx (43,7 KB)
├── 02_Fase_Preparar_Prepare/ (3 elementos)
│   ├── 02_Descripcion_Fuentes_y_ROCCC.docx (43,5 KB)
│   ├── datos_crudos_raw/ (3 elementos)
│   │   ├── DataScienceSalaries_2020_2024_20261110_v01_raw.csv (671,1 KB)
│   │   ├── INE_ESI_2025_ReferenciaNacional_20261110_v01_raw.csv (0,5 KB)
│   │   └── StackOverflow_DeveloperSurvey_2024_20261111_v01_raw.csv.gz (16.455,0 KB)
│   └── scripts/ (1 elementos)
│       └── 02_descargar_getonboard.py (3,3 KB)
├── 03_Fase_Procesar_Process/ (3 elementos)
│   ├── 03_Documentacion_Limpieza_y_Changelog.docx (46,5 KB)
│   ├── datos_limpios_processed/ (5 elementos)
│   │   ├── DataScienceSalaries_2020_2024_20261111_v01_clean.csv (1.527,8 KB)
│   │   ├── INE_ESI_2025_ReferenciaNacional_20261111_v01_clean.csv (0,7 KB)
│   │   ├── Matriz_N30_19_Paises_LatAm.csv (3,3 KB)
│   │   ├── StackOverflow_LatAm_2024_20261111_v01_clean.csv (757,3 KB)
│   │   └── StackOverflow_Tecnologias_2024_20261111_v01_clean.csv (2.675,1 KB)
│   └── scripts/ (2 elementos)
│       ├── 03_limpieza_y_validacion.py (35,2 KB)
│       └── resumen_validacion_fase3.json (4,9 KB)
├── 04_Fase_Analizar_Analyze/ (4 elementos)
│   ├── 04_Resumen_Analisis_SQL_y_Python.docx (43,4 KB)
│   ├── resumenes/ (42 elementos)
│   │   ├── cifras_oficiales.json (39,1 KB)
│   │   ├── resumen_fase4_completo.json (78,2 KB)
│   │   ├── resumen_ic_diferencias.csv (1,2 KB)
│   │   ├── resumen_p1_tecnologias_gob_vs_so.csv (8,1 KB)
│   │   ├── resumen_p2_bandas_chile_local.csv (0,9 KB)
│   │   ├── resumen_p2_bandas_remoto_sin_pais.csv (0,8 KB)
│   │   ├── resumen_p2_salarios_experiencia.csv (2,1 KB)
│   │   ├── resumen_p3_comparacion_ine_chile_local.csv (0,9 KB)
│   │   ├── resumen_p3_salarios_modalidad_vs_ine.csv (2,8 KB)
│   │   ├── resumen_p4_dss_eeuu_anio_tamano.csv (1,5 KB)
│   │   ├── resumen_p4_dss_eeuu_temporal.csv (0,9 KB)
│   │   ├── resumen_p4_tamano_empresa_so.csv (2,5 KB)
│   │   ├── resumen_paises_so_latam_n30.csv (1,2 KB)
│   │   ├── resumen_pub_bandas_chile_local.csv (0,9 KB)
│   │   ├── resumen_pub_bandas_remoto_sin_pais.csv (0,8 KB)
│   │   ├── resumen_pub_ic_diferencias.csv (1,2 KB)
│   │   ├── resumen_pub_p2_gob_total.csv (0,4 KB)
│   │   ├── resumen_pub_p3_comparacion_ine_chile_local.csv (0,9 KB)
│   │   ├── resumen_q11_tecnologia_vs_salario.csv (3,6 KB)
│   │   ├── resumen_q12_modalidad_composicion_seniority.csv (0,3 KB)
│   │   ├── resumen_q13_gob_categorias.csv (1,3 KB)
│   │   ├── resumen_q14_modalidad_x_seniority.csv (3,7 KB)
│   │   ├── resumen_q15_tecnologia_x_seniority.csv (0,8 KB)
│   │   ├── resumen_sensibilidad_so_full_time.csv (1,1 KB)
│   │   ├── resumen_sensibilidades.csv (3,0 KB)
│   │   ├── sql_q01_control_integridad_left_join.csv (0,3 KB)
│   │   ├── sql_q02_tecnologias_cruce_demanda_vs_adopcion.csv (6,9 KB)
│   │   ├── sql_q03_gob_tecnologias_meta_20pct_having.csv (0,2 KB)
│   │   ├── sql_q04_gob_salarios_por_seniority.csv (0,3 KB)
│   │   ├── sql_q05_so_latam_salarios_por_experiencia.csv (0,6 KB)
│   │   ├── sql_q06_gob_salarios_por_modalidad_y_alcance.csv (0,3 KB)
│   │   ├── sql_q07_so_latam_salarios_por_modalidad.csv (0,4 KB)
│   │   ├── sql_q08_so_latam_salarios_por_tamano_empresa.csv (0,5 KB)
│   │   ├── sql_q09_dss_evolucion_2020_2024_y_tamano.csv (1,4 KB)
│   │   ├── sql_q10_so_chile_vs_resto_latam.csv (0,3 KB)
│   │   ├── sql_q11a_gob_tecnologia_vs_salario.csv (0,4 KB)
│   │   ├── sql_q11b_so_latam_tecnologia_vs_salario.csv (5,7 KB)
│   │   ├── sql_q12_gob_modalidad_composicion_seniority.csv (0,3 KB)
│   │   ├── sql_q13_gob_salarios_por_categoria.csv (0,9 KB)
│   │   ├── sql_q14_gob_salarios_estratificados_seniority_alcance.csv (0,4 KB)
│   │   ├── sql_q14b_gob_salarios_estratificados_seniority_modalidad.csv (0,6 KB)
│   │   └── sql_q15_gob_tecnologia_estratificada_seniority.csv (0,4 KB)
│   ├── scripts/ (1 elementos)
│   │   └── 04_analisis_estadistico_python.py (104,0 KB)
│   └── sql/ (1 elementos)
│       └── 04_consultas_analisis.sql (23,5 KB)
├── 05_Fase_Compartir_Share/ (5 elementos)
│   ├── 05_Diseno_Visual_Tableau_y_Presentacion.docx (51,3 KB)
│   ├── 05_Presentacion_Ejecutiva_30min.pdf (3.140,7 KB)
│   ├── Datos_Consolidados_Tableau_Public.xlsx (32,7 KB)
│   ├── scripts/ (1 elementos)
│   │   └── 05_generar_visualizaciones_y_deck.py (124,4 KB)
│   └── visualizaciones/ (8 elementos)
│       ├── 01_demanda_vs_adopcion_p1.png (464,7 KB)
│       ├── 02_matriz_volumen_vs_salario_q11.png (670,6 KB)
│       ├── 03_mapa_calor_tecnologias_mercado.png (539,2 KB)
│       ├── 04_bandas_salariales_experiencia_p2.png (360,4 KB)
│       ├── 05_modalidades_vs_ine_y_causalidad_p3_q12.png (396,4 KB)
│       ├── 06_paises_latam_y_tamano_empresa_p4.png (419,9 KB)
│       ├── 07_evolucion_dss_2020_2024_p4.png (365,8 KB)
│       └── manifiesto_graficos.json (47,8 KB)
├── 06_Fase_Actuar_Act/ (2 elementos)
│   ├── 06_Plan_de_Accion_y_Conclusiones_Finales.docx (46,5 KB)
│   └── kaggle_notebook_portafolio.ipynb (303,1 KB)
├── apple-touch-icon.png (41,3 KB)
├── CHANGELOG.md (77,3 KB)
├── DATA_LICENSES.md (4,2 KB)
├── descargas/ (12 elementos)
│   ├── 05_Presentacion_Ejecutiva_30min.pdf (3.140,7 KB)
│   ├── Bandas_Salariales_y_Saltos_Seniority.csv (2,2 KB)
│   ├── Datos_Consolidados_Tableau_Public.xlsx (32,7 KB)
│   ├── Datos_Limpios_Completos_GitHub.zip (297,0 KB)
│   ├── Explorador_Datasets_Consolidados.json (38,3 KB)
│   ├── kaggle_dataset/ (13 elementos)
│   │   ├── DataScienceSalaries_2020_2024_20261111_v01_clean.csv (1.527,8 KB)
│   │   ├── dataset-metadata.json (45,2 KB)
│   │   ├── gob_agregado_bandas_chile_local.csv (0,9 KB)
│   │   ├── gob_agregado_bandas_remoto_sin_pais.csv (0,8 KB)
│   │   ├── gob_agregado_control_integridad.csv (0,3 KB)
│   │   ├── gob_agregado_ic_diferencias.csv (1,2 KB)
│   │   ├── gob_agregado_modalidad.csv (0,3 KB)
│   │   ├── gob_agregado_modalidad_vs_ine.csv (2,8 KB)
│   │   ├── gob_agregado_tecnologias.csv (7,1 KB)
│   │   ├── INE_ESI_2025_ReferenciaNacional_20261111_v01_clean.csv (0,7 KB)
│   │   ├── Matriz_N30_19_Paises_LatAm.csv (3,3 KB)
│   │   ├── StackOverflow_LatAm_2024_20261111_v01_clean.csv (757,3 KB)
│   │   └── StackOverflow_Tecnologias_2024_20261111_v01_clean.csv (2.675,1 KB)
│   ├── kaggle_notebook_portafolio.ipynb (303,1 KB)
│   ├── LEEME_Celdas_Vacias.md (13,1 KB)
│   ├── LEEME_Licencias.txt (3,0 KB)
│   ├── Matriz_N30_19_Paises_LatAm.csv (3,3 KB)
│   ├── Matriz_Validacion_Integridad_Calidad.csv (3,2 KB)
│   └── StackOverflow_LatAm_19_Paises_2024.csv (757,3 KB)
├── DIARIO_DE_DATOS_BITACORA.docx (42,9 KB)
├── explorador_datasets.json (38,3 KB)
├── favicon-32x32.png (2,6 KB)
├── favicon-512x512.png (209,0 KB)
├── favicon.ico (0,9 KB)
├── favicon.png (227,2 KB)
├── index.html (192,8 KB)
├── LICENSE (1,1 KB)
├── og_image_1200x630.png (81,2 KB)
├── portada_kaggle_1600x800.png (93,8 KB)
├── README.md
├── requirements.txt (0,2 KB)
└── scripts/ (18 elementos)
    ├── actualizar_documentos_docx.py (15,3 KB)
    ├── actualizar_index_html.py (6,2 KB)
    ├── actualizar_readme.py (5,0 KB)
    ├── celdas_vacias.json (24,7 KB)
    ├── celdas_vacias.py (4,1 KB)
    ├── diccionario_columnas_kaggle.json (21,3 KB)
    ├── ejecutar_todo.py (5,1 KB)
    ├── formato_dinero.py (3,0 KB)
    ├── generar_descargas.py (32,2 KB)
    ├── generar_y_ejecutar_cuaderno.py (7,0 KB)
    ├── kaggle_descripcion_dataset.md (3,4 KB)
    ├── kaggle_pagina_publicada.json (39,8 KB)
    ├── kaggle_procedencia.json (1,3 KB)
    ├── plantillas/ (10 elementos)
    │   ├── 01_Fase_Preguntar_Ask/ (2 elementos)
    │   │   ├── 01_Alcance_del_Trabajo_SOW.docx (41,5 KB)
    │   │   └── 01_Declaracion_Tarea_Empresarial.docx (42,9 KB)
    │   ├── 02_Fase_Preparar_Prepare/ (1 elementos)
    │   │   └── 02_Descripcion_Fuentes_y_ROCCC.docx (42,7 KB)
    │   ├── 03_Fase_Procesar_Process/ (1 elementos)
    │   │   └── 03_Documentacion_Limpieza_y_Changelog.docx (45,6 KB)
    │   ├── 04_Fase_Analizar_Analyze/ (1 elementos)
    │   │   └── 04_Resumen_Analisis_SQL_y_Python.docx (42,3 KB)
    │   ├── 05_Fase_Compartir_Share/ (1 elementos)
    │   │   └── 05_Diseno_Visual_Tableau_y_Presentacion.docx (49,9 KB)
    │   ├── 06_Fase_Actuar_Act/ (1 elementos)
    │   │   └── 06_Plan_de_Accion_y_Conclusiones_Finales.docx (45,5 KB)
    │   ├── cuaderno_plantillas.json (27,6 KB)
    │   ├── DIARIO_DE_DATOS_BITACORA.docx (41,7 KB)
    │   ├── index.html (188,1 KB)
    │   └── README.md (12,6 KB)
    ├── politica_publicacion.py (33,0 KB)
    ├── tableau_fuentes_de_datos.json (0,7 KB)
    ├── tableau_textos_publicados.json (10,3 KB)
    └── validar_consistencia.py (8,5 KB)
```

---

## Cómo Reproducir este Proyecto

### Requisitos Previos
- Python 3.11 o superior (pandas 3 y numpy 2.5 no se instalan en 3.10; las piezas publicadas se generaron con Python 3.13 y las versiones exactas de `requirements.txt`)
- Git

### Instrucciones Paso a Paso
```bash
# 1. Clonar el repositorio
git clone https://github.com/jmryanez/mercado-tech-chile-latam-2026.git
cd mercado-tech-chile-latam-2026

# 2. Crear y activar entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Descargar las ofertas de Get on Board (sus términos no permiten redistribuirlas,
#    por eso no vienen en el repositorio)
python3 02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py

# 5. Ejecutar el orquestador maestro reproducible
python3 scripts/ejecutar_todo.py
```

**Importante:** una descarga nueva no reproduce las cifras de Get on Board de este estudio: la API entrega solo las ofertas vigentes al día de la descarga y la limpieza conserva únicamente las publicadas entre el 2026-01-01 y el 2026-11-10. Para verificar el archivo original, su huella sha256 está en `DATA_LICENSES.md`. Stack Overflow, Data Science Salaries e INE vienen incluidos y se reproducen tal cual. Sin el archivo de Get on Board, el orquestador se detiene en el paso 1 porque todas las fases lo usan; para revisar las cifras publicadas sin descargar nada, el cuaderno de Kaggle trabaja solo con los agregados.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [Data Science Salaries 2024 (Kaggle)](https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) (Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0) • [INE, ESI 2025](https://www.ine.gob.cl/) (Instituto Nacional de Estadísticas de Chile).*
