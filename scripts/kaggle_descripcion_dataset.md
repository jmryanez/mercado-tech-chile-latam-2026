Datos limpios y validados del estudio de caso "Mercado laboral y salarios en tecnología (Chile y Latinoamérica 2024–2026)", desarrollado para el Certificado Profesional de Análisis de Datos de Google.

Contenido
- StackOverflow_LatAm_2024 y StackOverflow_Tecnologias_2024: encuestados de 19 países de Latinoamérica de la Stack Overflow Developer Survey 2024, con salario mensual normalizado y tecnologías usadas.
- DataScienceSalaries_2020_2024: serie salarial de analítica y ciencia de datos 2020–2024 (en el estudio se usa solo Estados Unidos).
- INE_ESI_2025: indicadores oficiales de ingreso neto mensual de la Encuesta Suplementaria de Ingresos 2025 del INE de Chile.
- Matriz_N30_19_Paises_LatAm: por país, tamaño de muestra, si cumple la regla práctica N ≥ 30, mediana, p25 y p75 de los 19 países (exploratorias si N < 30) e IC 95% de la mediana solo para los que la cumplen.
- gob_agregado_*: estadísticas agregadas calculadas por el autor a partir de la API pública de [Get on Board](https://www.getonbrd.com) (corte 2026-11-10): bandas salariales por nivel de seniority agrupado, demanda de tecnologías, modalidad e intervalos bootstrap. Los niveles de seniority se agrupan para que ningún grupo de menos de 5 ofertas pueda deducirse cruzando tablas, los grupos con N menor a 15 publican solo su N. Los términos de la API de Get on Board no permiten publicar sus ofertas como dataset, por eso aquí solo hay agregados.

Celdas vacías: no son datos perdidos. La descripción de cada columna dice en qué filas quedan vacías y por qué (por ejemplo, estadísticos de grupos con N menor a 15 o intervalos de países exploratorios).

Fuentes y licencias
- Stack Overflow Annual Developer Survey 2024 (https://survey.stackoverflow.co/2024/) — ODbL 1.0 / DbCL 1.0.
- Data Science Salaries 2024, de Sazidul Islam en Kaggle, con datos de ai-jobs.net (https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) — ODbL 1.0 / DbCL 1.0.
- INE Chile, Encuesta Suplementaria de Ingresos 2025 (https://www.ine.gob.cl/) — cita de la fuente oficial.
- [Get on Board](https://www.getonbrd.com) — fuente de los agregados gob_agregado_*.

Análisis completo, código y documentación:
https://github.com/jmryanez/mercado-tech-chile-latam-2026
Sitio del estudio:
https://jmryanez.github.io/mercado-tech-chile-latam-2026/