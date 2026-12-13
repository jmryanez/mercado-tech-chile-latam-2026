# Mercado Laboral y Salarios en Tecnología en Chile y Latinoamérica (2024–2026)

*Caso de estudio con cliente y partes interesadas simulados (ejercicio académico)*

🏷️ **Versión del estudio:** v{{meta_version.str}} ({{meta_fecha_estudio.str}}) • [Registro de cambios](CHANGELOG.md)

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

Este proyecto investiga qué tecnologías concentran la demanda en las ofertas vigentes de Get on Board para Chile Local y remotas sin país declarado (**Get on Board API v0**, corte 2026-11-10, zona America/Santiago, N={{gob_total_ofertas.val}} ofertas / N={{gob_salarios_validos_total.val}} salarios válidos) frente a la adopción técnica declarada en Chile y Latinoamérica (**Stack Overflow Developer Survey 2024**, {{so_latam_paises_total.str}} países, N={{so_latam_encuestados_total.str}} encuestados / N={{so_latam_salarios_validos.str}} salarios válidos; Chile N={{so_chile_encuestados.val}} / N={{so_chile_salarios_validos.val}} salarios), contextualizadas contra la serie internacional **Data Science Salaries 2020–2024** (N={{dss_total_registros.str}} registros en total; N={{dss_eeuu_total.str}} residentes en EE.UU.) y la línea base nacional chilena **INE ESI 2025** ({{ine_esi_mediana_clp.str}}/mes mediana = {{ine_esi_mediana_usd.str}} al Dólar Observado BCCh de {{dolar_observado_bcch.str}} CLP/USD al 2026-11-10; media {{ine_media_clp.str}} CLP = {{ine_media_usd.str}} USD).

**Datos de Get on Board:** las ofertas vienen de la API pública de [Get on Board](https://www.getonbrd.com) (corte 2026-11-10). Sus términos no permiten publicar esas ofertas como dataset, así que este repositorio publica solo estadísticas agregadas (este README, el sitio, el [dataset agregado en Kaggle](https://www.kaggle.com/datasets/manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026) y el tablero de Tableau Public). El archivo original de la descarga se conserva fuera del repositorio y se puede verificar con su huella sha256, publicada en DATA_LICENSES.md; el script `02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py` muestra cómo se descargó y repite la descarga con las ofertas vigentes del día en que se ejecuta.

Las 4 poblaciones se analizan **de forma estrictamente separada** (sin promediar ni fusionar registros entre encuestas y bolsas de empleo) y bajo control de tamaño muestral **N ≥ 30** (**Curso 4, Módulo 1**).

---

## Conclusiones Estratégicas del Negocio (Fase 6 • Actuar)

### 1. Demanda vs. Adopción Tecnológica (P1)
{{gob_tecnologias_sobre_20_n.palabra_titulo}} tecnologías superan el 20% de las ofertas en Get on Board: SQL ({{gob_demanda_sql_pct.str}}, N={{gob_demanda_sql_n.val}}), AWS ({{gob_demanda_aws_pct.str}}, N={{gob_demanda_aws_n.val}}) y Python ({{gob_demanda_python_pct.str}}, N={{gob_demanda_python_n.val}}). En plataformas Cloud, solo AWS supera el umbral del 20%, mientras que Google Cloud ({{gob_demanda_gcp_pct.str}}, N={{gob_demanda_gcp_n.val}}) y Microsoft Azure ({{gob_demanda_azure_pct.str}}, N={{gob_demanda_azure_n.val}}) se sitúan por debajo del umbral estratégico. Azure se muestra lado a lado: {{gob_demanda_azure_pct.str}} de las ofertas de Get on Board y {{so_chile_adopcion_azure_pct.str}} de uso en Chile según Stack Overflow ({{tech_azure_moe_chile.str}}); son poblaciones distintas y sus porcentajes no se restan. La adopción de Stack Overflow se calcula sobre todos los encuestados ({{so_latam_total.str}} en LatAm y {{so_chile_total.str}} en Chile), incluidos los {{so_latam_sin_tecnologias_n.str}} de LatAm que no marcaron tecnologías.

![Demanda vs Adopción Top 3](05_Fase_Compartir_Share/visualizaciones/01_demanda_vs_adopcion_p1.png)

### 2. Progresión Salarial y Bandas de Seniority (P2)
Bajo la regla única de publicación, las ofertas de Get on Board se presentan consolidadas en perfiles agrupados: en Chile Local, la mediana salarial es {{pub_cl_semi_senior_mediana.str}} USD en Semi-Senior (N={{pub_cl_semi_senior_n.val}}, p25 {{pub_cl_semi_senior_p25.usd}}, p75 {{pub_cl_semi_senior_p75.usd}}) y {{pub_cl_senior_lead_mediana.str}} USD en Senior + Lead (N={{pub_cl_senior_lead_n.val}}, p25 {{pub_cl_senior_lead_p25.usd}}, p75 {{pub_cl_senior_lead_p75.usd}}), representando un salto de {{pub_cl_salto_semi_senior_lead_pct.str}} en mediana. En el conjunto total de Get on Board (Chile + remotas sin país declarado), la mediana para los perfiles iniciales (Junior + Trainee + Semi-Senior) es {{pub_tot_resto_mediana.str}} USD (N={{pub_tot_resto_n.val}}) y para Senior + Lead es {{pub_tot_senior_lead_mediana.str}} USD (N={{pub_tot_senior_lead_n.val}}), con un incremento de {{pub_tot_salto_pct.str}}. En Stack Overflow Chile agregado (N={{so_chile_salarios_validos.val}}), la mediana es {{so_chile_mediana.str}} USD ({{so_chile_pesos_ref.str}}). En Stack Overflow LatAm, entre tramos consecutivos de años de experiencia, el mayor salto porcentual de la mediana ocurre {{so_mayor_salto_tramo.texto}}.

![Bandas Salariales por Seniority](05_Fase_Compartir_Share/visualizaciones/04_bandas_salariales_experiencia_p2.png)

### 3. Modalidad Laboral, Alcance y Comparación INE (P3)
Medianas mensuales por modalidad en Get on Board: {{gob_modalidades_mediana_resumen.str}}. La mayor proporción de cargos Senior o Lead en remoto no explica toda la diferencia: dentro del grupo Senior + Lead, las ofertas remotas sin país declarado superan a Chile Local en una diferencia observada de {{pub_ic_senior_lead_diff.str}} USD ({{pub_ic_senior_lead_diff.ic}}). Modalidad y alcance no se pueden separar con estos datos, y no se sabe si las ofertas remotas admiten residentes en Chile. Frente a la mediana nacional del INE ESI 2025 ({{ine_esi_mediana_clp.str}} / {{ine_esi_mediana_usd.str}}, convertida al Dólar Observado del Banco Central de Chile de {{dolar_observado_bcch.str}} CLP/USD al 2026-11-10), los cargos Semi-Senior en Chile Local ({{pub_cl_semi_senior_mediana.str}} USD mediana) representan {{ratio_cl_semi_vs_ine_mediana.str}} la mediana del INE (+{{salto_cl_semi_vs_ine_pct.str}} sobre ella).

![Modalidades vs INE y Causalidad](05_Fase_Compartir_Share/visualizaciones/05_modalidades_vs_ine_y_causalidad_p3_q12.png)

### 4. Posicionamiento Regional y Serie Temporal (P4)
En Latinoamérica (Stack Overflow 2024, N ≥ 30), Uruguay registra la mayor mediana muestral ({{so_uruguay_mediana.str}} USD, N={{so_uruguay_n.val}}). Chile ({{so_chile_mediana.str}} USD, N={{so_chile_salarios_validos.val}}) no muestra diferencias concluyentes frente a Argentina ({{so_argentina_mediana.str}} USD, N={{so_argentina_n.val}}), México ({{so_mexico_mediana.str}} USD, N={{so_mexico_n.val}}) y Colombia ({{so_colombia_mediana.str}} USD, N={{so_colombia_n.val}}) (todos los intervalos de confianza bootstrap del 95% de las diferencias con Chile incluyen el 0). Brasil registra {{so_brasil_mediana.str}} USD (N={{so_brasil_n.val}}) y Venezuela {{so_venezuela_mediana.str}} USD (N={{so_venezuela_n.val}}). Por tamaño de empresa (Stack Overflow LatAm), la mediana mensual es {{so_tamano_pequena_mediana.str}} USD en {{so_tamano_pequena_mediana.grupo}} ({{so_tamano_pequena_mediana.n_str}}), {{so_tamano_mediana_mediana.str}} USD en {{so_tamano_mediana_mediana.grupo}} ({{so_tamano_mediana_mediana.n_str}}) y {{so_tamano_grande_mediana.str}} USD en {{so_tamano_grande_mediana.grupo}} ({{so_tamano_grande_mediana.n_str}}); es una asociación descriptiva, no un efecto calculado del tamaño. En Data Science Salaries (residentes en EE.UU.), la mediana pasó de {{dss_eeuu_2020_mediana.str}} USD en 2020 (N={{dss_eeuu_2020_mediana.n}} < 30) a {{dss_eeuu_2023_mediana.str}} USD en 2023 ({{dss_eeuu_2023_mediana.n_str}}) y {{dss_eeuu_2024_mediana.str}} USD en 2024 (N={{dss_eeuu_2024_mediana.n}}).

![Posicionamiento Regional LatAm](05_Fase_Compartir_Share/visualizaciones/06_paises_latam_y_tamano_empresa_p4.png)
![Evolución Temporal DSS EE.UU.](05_Fase_Compartir_Share/visualizaciones/07_evolucion_dss_2020_2024_p4.png)

### 5. Matriz Volumen vs. Compensación y Efecto Cloud (Q11)
Al cruzar volumen de demanda con salarios en el grupo Senior + Lead de Get on Board, las vacantes que solicitan plataformas Cloud presentan una diferencia observada de {{pub_sl_cloud_diff.str}} USD frente a vacantes sin Cloud ({{pub_sl_cloud_diff.ic}}). El intervalo de confianza bootstrap del 95% incluye el 0, por lo que la diferencia no resulta concluyente al controlar por seniority.

![Matriz Volumen vs Salario](05_Fase_Compartir_Share/visualizaciones/02_matriz_volumen_vs_salario_q11.png)

---

## Tabla de Recomendaciones Estratégicas (Fase 6 • Actuar)

A partir de los hallazgos con N ≥ 30, se establece la siguiente matriz de implementación Qué / Quién / Cuándo / KPI:

| # | Qué hay que hacer (Acción concreta) | Quién debería hacerlo | Cuándo (Plazo) | Indicador Clave de Rendimiento (KPI) |
|---|---|---|---|---|
| **1** | Alinear currículo formativo a las {{gob_tecnologias_sobre_20_n.palabra}} tecnologías líderes (SQL, AWS, Python) con electivos en cloud computing. | Academia de formación digital | Mes 1 (30 Días) | Porcentaje de cobertura de tecnologías top en sílabos (meta: ≥ 80% sobre las {{gob_tecnologias_sobre_20_n.palabra}} tecnologías ≥ 20%). |
| **2** | Calibrar bandas salariales diferenciando explícitamente entre vacantes de Chile Local y Remoto sin país declarado. | Consultora de RRHH tech | Mes 2 (60 Días) | Tasa de ofertas con salario publicado clasificadas por alcance local vs remoto (meta: 100%). |
| **3** | Diseñar rutas de transición y nivelación técnica hacia perfiles Senior + Lead con foco en diseño de sistemas y arquitectura cloud. | Academia y Consultora en conjunto | Mes 3 (90 Días) | Brecha observada entre tramos Semi-Senior y Senior + Lead (línea base: {{pub_cl_salto_semi_senior_lead_pct.str}} en Chile Local; meta: volver a medirla a los 90 días con N ≥ 30 en ambos tramos). |

---

## Estructura del Repositorio

```text
{{tree}}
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
