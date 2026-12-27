# Celdas vacías en los datos publicados

Las celdas vacías no son datos perdidos: cada columna con celdas vacías tiene un motivo, explicado aquí. En Tableau aparecen como NULL. Este archivo se genera desde scripts/celdas_vacias.json, el mismo registro que usan la hoja LEEME_Poblaciones del Excel de Tableau y las descripciones de columnas del dataset de Kaggle.

## Archivos CSV (carpeta descargas, zip de GitHub y dataset de Kaggle)

### Matriz_N30_19_Paises_LatAm.csv

- `ic95_mediana_inf_usd`: Vacío en los países con menos de 30 salarios válidos (exploratorios): no se calcula intervalo de confianza.
- `ic95_mediana_sup_usd`: Vacío en los países con menos de 30 salarios válidos (exploratorios): no se calcula intervalo de confianza.

### StackOverflow_LatAm_2024_20261111_v01_clean.csv

- `years_code_pro_num`: Vacío cuando la encuesta no trae años de experiencia profesional (YearsCodePro sin respuesta).
- `salary_yearly_usd_raw`: Vacío cuando la encuesta no trae la remuneración anual convertida a USD (ConvertedCompYearly): la persona no la declaró o Stack Overflow no la convirtió.
- `salary_yearly_usd_clean`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `salario_mensual_usd`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `salario_mensual_clp_ref`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `motivo_exclusion_salario`: Vacío cuando el salario es válido o la remuneración no viene convertida a USD en la encuesta: solo se llena cuando un salario se anuló.

*Fuentes: [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### gob_agregado_bandas_chile_local.csv

- `mediana_usd`: Vacío en el grupo con menos de 15 ofertas con sueldo válido: de ese grupo solo se publica el N.
- `p25_usd`: Vacío en el grupo con menos de 15 ofertas con sueldo válido: de ese grupo solo se publica el N.
- `p75_usd`: Vacío en el grupo con menos de 15 ofertas con sueldo válido: de ese grupo solo se publica el N.
- `amplitud_p25_p75_usd`: Vacío en el grupo con menos de 15 ofertas con sueldo válido: de ese grupo solo se publica el N.
- `mediana_clp_ref`: Vacío en el grupo con menos de 15 ofertas con sueldo válido: de ese grupo solo se publica el N.

### gob_agregado_modalidad_vs_ine.csv

- `nota`: Vacío en las filas de Stack Overflow, porque la nota se refiere solo a Get on Board.
- `media_usd`: Vacío en las filas de Get on Board: los promedios de Get on Board no se publican, porque combinando promedios de grupos que se solapan se deduce el de un grupo pequeño; se publican la mediana y los cuartiles.
- `media_clp_ref`: Vacío en las filas de Get on Board: los promedios de Get on Board no se publican, porque combinando promedios de grupos que se solapan se deduce el de un grupo pequeño; se publican la mediana y los cuartiles.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### StackOverflow_LatAm_19_Paises_2024.csv

- `years_code_pro_num`: Vacío cuando la encuesta no trae años de experiencia profesional (YearsCodePro sin respuesta).
- `salary_yearly_usd_raw`: Vacío cuando la encuesta no trae la remuneración anual convertida a USD (ConvertedCompYearly): la persona no la declaró o Stack Overflow no la convirtió.
- `salary_yearly_usd_clean`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `salario_mensual_usd`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `salario_mensual_clp_ref`: Vacío cuando no hay salario válido: la remuneración no viene convertida a USD en la encuesta o se anuló (el motivo está en motivo_exclusion_salario).
- `motivo_exclusion_salario`: Vacío cuando el salario es válido o la remuneración no viene convertida a USD en la encuesta: solo se llena cuando un salario se anuló.

*Fuentes: [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### Bandas_Salariales_y_Saltos_Seniority.csv

- `p25_usd`: Vacío en grupos con menos de 15 ofertas con sueldo válido: solo se publica su N.
- `mediana_usd`: Vacío en grupos con menos de 15 ofertas con sueldo válido: solo se publica su N.
- `p75_usd`: Vacío en grupos con menos de 15 ofertas con sueldo válido: solo se publica su N.
- `iqr_usd`: Vacío en grupos con menos de 15 ofertas con sueldo válido: solo se publica su N.
- `clp`: Vacío en grupos con menos de 15 ofertas con sueldo válido: solo se publica su N.
- `ic95_mediana_inf_usd`: Vacío en Get on Board (se publica agregada) o en grupos con menos de 5 salarios válidos.
- `ic95_mediana_sup_usd`: Vacío en Get on Board (se publica agregada) o en grupos con menos de 5 salarios válidos.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10).*

### gob_agregado_tecnologias.csv

- `n_gob_chile_local`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `n_gob_remoto`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `pct_gob_chile_local`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `pct_gob_remoto`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.

### gob_agregado_control_integridad.csv

- `media_con_duplicacion_join_1aN_usd`: Vacía en la fila de Get on Board: sus promedios no se publican en las tablas (combinando promedios se deducen grupos pequeños). El efecto de la duplicación 1:N se muestra en la fila de Stack Overflow; en Get on Board se aplicó el mismo control (cálculo por oferta única) sin publicar sus promedios.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### resumen_ic_diferencias.csv

- `ic95_inf_usd`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): por la regla N ≥ 30 del estudio no se calcula el intervalo de confianza; se publica solo la diferencia observada.
- `ic95_sup_usd`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): por la regla N ≥ 30 del estudio no se calcula el intervalo de confianza; se publica solo la diferencia observada.
- `concluyente`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): sin intervalo de confianza no se dice si la diferencia es concluyente.

### gob_agregado_ic_diferencias.csv

- `ic95_inf_usd`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): por la regla N ≥ 30 del estudio no se calcula el intervalo de confianza; se publica solo la diferencia observada.
- `ic95_sup_usd`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): por la regla N ≥ 30 del estudio no se calcula el intervalo de confianza; se publica solo la diferencia observada.
- `concluyente`: Vacía cuando algún grupo de la comparación tiene N < 30 (comparación exploratoria): sin intervalo de confianza no se dice si la diferencia es concluyente.

## Excel de Tableau Public (Datos_Consolidados_Tableau_Public.xlsx)

### Hoja P1_Tecnologias_Largo

- `moe_pp`: Vacía en las filas de Get on Board: es un conteo de las ofertas de Get on Board en el alcance del estudio al corte, no una muestra de encuesta, así que no lleva margen de error muestral.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10).*

### Hoja P2_Experiencia

- `seniority_nivel`: Vacía en las filas de Stack Overflow y Data Science Salaries. Cada fuente guarda su experiencia en su propia columna: Get on Board en seniority_nivel, Stack Overflow en tramo_experiencia y Data Science Salaries en experiencia_es.
- `tramo_experiencia`: Vacía en las filas de Get on Board y Data Science Salaries, porque solo Stack Overflow usa tramos de años de experiencia.
- `experiencia_es`: Vacía en las filas de Get on Board y Stack Overflow, porque solo Data Science Salaries usa estos niveles.
- `min_usd`: Vacía en las filas de Get on Board: no se publican mínimos para no exponer ofertas individuales.
- `max_usd`: Vacía en las filas de Get on Board: no se publican máximos para no exponer ofertas individuales.
- `media_usd`: Vacía en las filas de Get on Board: sus promedios no se publican (combinando promedios de grupos que se solapan se deduce el de un grupo pequeño); se publican la mediana y los cuartiles.
- `media_clp_ref`: Vacía en las filas de Get on Board: sus promedios no se publican (combinando promedios de grupos que se solapan se deduce el de un grupo pequeño); se publican la mediana y los cuartiles.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0) • [Data Science Salaries 2024 (Kaggle)](https://www.kaggle.com/datasets/sazidthe1/data-science-salaries) (Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0).*

### Hoja Q11_Tech_vs_Salario

- `min_usd`: Vacía en las filas de Get on Board: no se publican mínimos para no exponer ofertas individuales.
- `max_usd`: Vacía en las filas de Get on Board: no se publican máximos para no exponer ofertas individuales.
- `gob_n_ofertas`: Vacía en las filas de Stack Overflow, porque es un dato de Get on Board.
- `pct_demanda_gob_total`: Vacía en las filas de Stack Overflow, porque es un dato de Get on Board.
- `so_n_latam`: Vacía en las filas de Get on Board, porque es un dato de Stack Overflow.
- `pct_adopcion_latam`: Vacía en las filas de Get on Board, porque es un dato de Stack Overflow.
- `media_usd`: Vacía en las filas de Get on Board: sus promedios no se publican (combinando promedios de grupos que se solapan se deduce el de un grupo pequeño); se publican la mediana y los cuartiles.
- `media_clp_ref`: Vacía en las filas de Get on Board: sus promedios no se publican (combinando promedios de grupos que se solapan se deduce el de un grupo pequeño); se publican la mediana y los cuartiles.

*Fuentes: [Get on Board](https://www.getonbrd.com) (API pública, corte 2026-11-10) • [Stack Overflow Developer Survey 2024](https://survey.stackoverflow.co/2024/) (ODbL 1.0 / DbCL 1.0).*

### Hoja Q13_Categorias_GOB

- `mediana_usd`: Vacía en las categorías con menos de 15 ofertas con sueldo válido: de esos grupos solo se publica el N.
- `p25_usd`: Vacía en las categorías con menos de 15 ofertas con sueldo válido: de esos grupos solo se publica el N.
- `p75_usd`: Vacía en las categorías con menos de 15 ofertas con sueldo válido: de esos grupos solo se publica el N.
- `amplitud_p25_p75_usd`: Vacía en las categorías con menos de 15 ofertas con sueldo válido: de esos grupos solo se publica el N.
- `mediana_clp_ref`: Vacía en las categorías con menos de 15 ofertas con sueldo válido: de esos grupos solo se publica el N.

### Hoja Mapa_LatAm_19_Paises

- `ic95_mediana_inf_usd`: Vacía en los países con menos de 30 salarios válidos (exploratorios): no se calcula intervalo de confianza.
- `ic95_mediana_sup_usd`: Vacía en los países con menos de 30 salarios válidos (exploratorios): no se calcula intervalo de confianza.

### Hoja P1_Tecnologias

- `n_gob_chile_local`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `n_gob_remoto`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `pct_gob_chile_local`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
- `pct_gob_remoto`: Vacío cuando la tecnología tiene menos de 5 ofertas en Chile Local o en Remoto sin país declarado: esos conteos (y su porcentaje) no se publican, y tampoco el del otro alcance, que permitiría deducirlo restando del total.
