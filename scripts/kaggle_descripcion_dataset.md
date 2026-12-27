Datos limpios y validados del estudio de caso "Mercado laboral y salarios en tecnología (Chile y Latinoamérica 2024–2026)", desarrollado para el Certificado Profesional de Análisis de Datos de Google.

Contenido
- StackOverflow_LatAm_2024 y StackOverflow_Tecnologias_2024: encuestados de 19 países de Latinoamérica de la Stack Overflow Developer Survey 2024, con salario mensual normalizado y tecnologías usadas.
- DataScienceSalaries_2020_2024: serie salarial de analítica y ciencia de datos 2020–2024 (en el estudio se usa solo Estados Unidos).
- INE_ESI_2025: indicadores oficiales de ingreso neto mensual de la Encuesta Suplementaria de Ingresos 2025 del INE de Chile.
- Matriz_N30_19_Paises_LatAm: por país, tamaño de muestra, si cumple la regla práctica N ≥ 30, mediana, p25 y p75 de los 19 países (exploratorias si N < 30) e IC 95% de la mediana solo para los que la cumplen.
- gob_agregado_*: estadísticas agregadas calculadas por el autor a partir de la API pública de [Get on Board](https://www.getonbrd.com) (corte 2026-11-10): bandas salariales por nivel de seniority agrupado, demanda de tecnologías, modalidad e intervalos bootstrap. Los niveles de seniority se agrupan para que ningún grupo de menos de 5 ofertas pueda deducirse cruzando tablas; los grupos con N menor a 15 publican solo su N. Los términos de la API de Get on Board no permiten publicar sus ofertas como dataset, por eso aquí solo hay agregados.

Celdas vacías: no son datos perdidos. La descripción de cada columna dice en qué filas quedan vacías y por qué (por ejemplo, estadísticos de grupos con N menor a 15 o intervalos de países exploratorios).

Fuentes y licencias (cada grupo de archivos conserva la de su fuente; no hay una licencia única para todo el dataset)
- StackOverflow_LatAm_2024, StackOverflow_Tecnologias_2024 y Matriz_N30_19_Paises_LatAm: derivados de Stack Overflow Annual Developer Survey 2024: https://survey.stackoverflow.co/2024/ (se comparten con su misma licencia: ODbL 1.0 para la base y DbCL 1.0 para los contenidos).
- DataScienceSalaries_2020_2024: derivado de Data Science Salaries 2024: https://www.kaggle.com/datasets/sazidthe1/data-science-salaries (Sazidul Islam, con datos de ai-jobs.net; con su misma licencia: ODbL 1.0 / DbCL 1.0).
- INE_ESI_2025: cifras oficiales de INE Chile, Encuesta Suplementaria de Ingresos 2025: https://www.ine.gob.cl/ (reproducidas citando la fuente según los términos del INE; no se relicencian).
- gob_agregado_*: estadísticas agregadas calculadas por el autor a partir de la API pública de [Get on Board](https://www.getonbrd.com). No incluyen ofertas ni se relicencian datos de Get on Board; su uso queda sujeto a los términos de su API: https://www.getonbrd.com/about/tos
- Montos en pesos chilenos (columnas en CLP): convertidos con el Dólar Observado del Banco Central de Chile: https://www.bcentral.cl/ (serie oficial al 2026-11-10).

Versión del estudio: 1.21.8.

Versiones: la nota de cada versión de este dataset dice a qué versión del estudio corresponden sus archivos. Una versión nueva del estudio que solo cambia textos, gráficos, el sitio o el tablero no cambia estos archivos ni crea aquí una versión nueva; el registro de cambios del repositorio (CHANGELOG.md) dice qué cambió en cada una.

Análisis completo, código y documentación:
https://github.com/jmryanez/mercado-tech-chile-latam-2026
Sitio del estudio:
https://jmryanez.github.io/mercado-tech-chile-latam-2026/