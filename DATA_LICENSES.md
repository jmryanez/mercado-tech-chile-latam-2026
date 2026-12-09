# Licencias de los Datos (Data Licenses)

Versión del estudio: 1.21.0. Este archivo se genera desde el registro único de fuentes (scripts/politica_publicacion.py), el mismo que produce descargas/LEEME_Licencias.txt. El proyecto usa 5 fuentes, cada una con sus propios términos de uso:

1. **Get on Board**: [https://www.getonbrd.com](https://www.getonbrd.com) (API pública, corte 2026-11-10)
   - Términos de uso de Get on Board, sección 7.1 (uso de la API pública): https://www.getonbrd.com/about/tos (consultados el 2026-12-08). Este proyecto cumple tres de sus condiciones así: (a) cita a Get on Board como fuente, con un enlace a https://www.getonbrd.com junto a cada estadística que muestra; (e) no vende, no licencia ni entrega a terceros los Datos Públicos de la API (las ofertas, los perfiles de empresas y las estadísticas que devuelve la API) como dataset, exportación masiva o feed; (i) usa el nombre Get on Board solo para esa atribución y no sugiere respaldo ni alianza con Get on Board. Los archivos gob_agregado_* del dataset de Kaggle y las demás tablas de Get on Board de este proyecto son agregados calculados por el autor (medianas, cuartiles y conteos de grupos con N ≥ 5; los grupos con N < 15 publican solo su N), no ofertas ni Datos Públicos de la API; esa es la lectura del autor de los términos, no una autorización de Get on Board. La condición (d) pide refrescar al menos cada 24 horas los Datos Públicos que se muestran; según esa misma lectura del autor, no se aplica a este estudio, que publica agregados propios de un corte fijo (2026-11-10) y no anuncios, así que esas cifras no se actualizan. Las ofertas individuales no se publican.
   - El archivo original de la descarga (`GetOnBoard_OfertasTech_2026_20261110_v01_raw.json`, 759 ofertas) se conserva fuera del repositorio. Su huella sha256 es `67748ef05044231faf17780abc2ee67cc35d4a0e079e3a7e50d59deef4312635`: quien reciba ese archivo puede comprobar que es exactamente el que usó el análisis.
   - Cómo se descargó: `02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py` (9 categorías tech, en inglés). Al ejecutarlo hoy trae las ofertas vigentes de ese día, no las del corte del estudio.

2. **Stack Overflow Developer Survey 2024**: [https://survey.stackoverflow.co/2024/](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0)
   - Base de datos bajo Open Database License (ODbL) 1.0 y contenidos bajo Database Contents License (DbCL) 1.0. Atribución: Stack Exchange Inc., Annual Developer Survey 2024. Los derivados se comparten con ODbL 1.0.

3. **Data Science Salaries 2024 (Kaggle)**: [https://www.kaggle.com/datasets/sazidthe1/data-science-salaries](https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) (Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0)
   - Base de datos bajo Open Database License (ODbL) 1.0 y contenidos bajo Database Contents License (DbCL) 1.0. Atribución: Data Science Salaries 2024, Sazidul Islam (Kaggle), con datos de ai-jobs.net. Los derivados se comparten con ODbL 1.0.
   - Archivo crudo del estudio: `data_science_salaries.csv` del dataset de Kaggle (6.599 registros).

4. **INE, ESI 2025**: [https://www.ine.gob.cl/](https://www.ine.gob.cl/) (Instituto Nacional de Estadísticas de Chile)
   - Estadísticas oficiales del Estado de Chile: se usan solo los tabulados publicados, citando a la fuente institucional (Instituto Nacional de Estadísticas, ESI 2025).
   - El Secreto Estadístico (Ley N° 17.374) protege los datos individuales de las personas encuestadas; aquí solo se usan los tabulados publicados.

5. **Banco Central de Chile, Dólar Observado**: [https://www.bcentral.cl/](https://www.bcentral.cl/) (serie oficial al 2026-11-10)
   - Serie oficial de acceso público: se usa el Dólar Observado al 2026-11-10 citando al Banco Central de Chile.
   - Solo aporta el tipo de cambio: cada pieza que convierte montos entre CLP y USD lo cita en el mismo bloque.

---
*Nota de licenciamiento*: La licencia MIT (archivo LICENSE) cubre solo el código del repositorio. La copia del cuaderno publicada en Kaggle queda bajo la licencia que Kaggle asigna a los cuadernos públicos (Apache 2.0). Ninguna de las dos licencias cubre los datos: cada conjunto de datos sigue los términos de su fuente.
