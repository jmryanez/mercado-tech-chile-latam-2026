# Licencias de los Datos (Data Licenses)

Este proyecto de análisis utiliza y procesa datos provenientes de 4 fuentes independientes, cada una sujeta a sus respectivos términos y condiciones de uso:

1. **Get on Board (Ofertas de Empleo Tecnológico 2026)**:
   - Datos públicos de avisos de empleo obtenidos a través de la API pública v0 (corte `2026-11-10 GMT-3`).
   - Fuente: [Get on Board](https://www.getonbrd.com), API pública. Los términos de uso de la API pública (https://www.getonbrd.com/about/tos, sección sobre la API pública) exigen citar a Get on Board con un enlace junto a cada estadística y no permiten ofrecer sus ofertas como dataset. Por eso el sitio, este repositorio, Kaggle y Tableau Public publican solo estadísticas agregadas; las ofertas individuales no se publican.
   - El archivo original de la descarga (`GetOnBoard_OfertasTech_2026_20261110_v01_raw.json`, 759 ofertas) se conserva fuera del repositorio. Su huella sha256 es `67748ef05044231faf17780abc2ee67cc35d4a0e079e3a7e50d59deef4312635`: quien reciba ese archivo puede comprobar que es exactamente el que usó el análisis.
   - Cómo se descargó: `02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py` (9 categorías tech, en inglés). Al ejecutarlo hoy trae las ofertas vigentes de ese día, no las del corte del estudio.

2. **Stack Overflow Annual Developer Survey 2024**:
   - Datos abiertos licenciados bajo la **Open Database License (ODbL) v1.0**.
   - Cualquier derecho en contenidos individuales de la base de datos está licenciado bajo la **Database Contents License (DbCL) v1.0**.
   - Atribución: © Stack Exchange Inc., Annual Developer Survey 2024.

3. **Data Science Salaries 2020–2024 (aijobs.net, publicado por foorilla)**:
   - Fuente: https://github.com/foorilla/ai-jobs-net-salaries (repositorio oficial del editor; la página ai-jobs.net/salaries/ ya no lleva al dataset).
   - Datos abiertos cedidos al dominio público mediante la licencia **Creative Commons CC0 1.0 Universal (CC0 1.0 Public Domain Dedication)**.
   - Libre de derechos de autor y restricciones patrimoniales a nivel mundial.

4. **Instituto Nacional de Estadísticas de Chile (INE) — Encuesta Suplementaria de Ingresos (ESI) 2025**:
   - Estadísticas oficiales del Estado de Chile. El Secreto Estadístico (Ley N° 17.374) protege los datos individuales de las personas encuestadas; aquí solo se usan los tabulados publicados.
   - Datos y tabulados de libre consulta y reproducción pública citando la fuente institucional oficial: *Instituto Nacional de Estadísticas (INE), ESI 2025*.

### Referencia de tipo de cambio
- **Banco Central de Chile (BCCh) — Tipo de Cambio Oficial**: Serie estadística oficial del Dólar Observado al `2026-11-10` ($969,80 CLP/USD) de acceso público y libre citación conforme a las políticas de transparencia del Banco Central de Chile.

---
*Nota de licenciamiento*: La licencia MIT del repositorio cubre solo el código fuente y los scripts de análisis; los datos utilizados y procesados siguen estrictamente las licencias y términos de uso de cada fuente respectiva.
