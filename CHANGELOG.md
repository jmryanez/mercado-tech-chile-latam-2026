# CHANGELOG — Portafolio Google Data Analytics (Caso Práctico)

Este archivo registra cronológicamente los cambios realizados en los datos, scripts y entregables del estudio **"Mercado Laboral y Salarios en Tecnología (Chile y LatAm)"**, siguiendo las directrices del **Curso 4 (Módulo 4: Registros de cambios)**.

---

## [1.21.8] - 2026-12-26 — Revisión completa contra el estándar de publicación (auditoría de Antigravity de la versión 1.21.7)

### Corregido
- **Gráfico 01 y diapositiva 4:** MongoDB aparece en 8,2% de las ofertas (56 de 679); decía 8,3% porque el porcentaje se redondeaba dos veces.
- **Moneda en cada monto:** los rótulos de los gráficos, las figuras del cuaderno y las celdas de las tablas del explorador y de los documentos dicen «$… USD» o «$… CLP». En las escalas de los ejes la moneda va en el título del eje.
- **Nombres de columnas con su unidad:** 4 columnas de `gob_agregado_control_integridad.csv` (dataset de Kaggle), `mediana_ft_usd` en la sensibilidad por jornada, los cuartiles de `Bandas_Salariales_y_Saltos_Seniority.csv` y las columnas de la celda 5 del cuaderno.
- **Versión visible:** la dicen el README, el sitio, los 8 documentos, la portada del PDF, el cuaderno, la hoja LEEME del Excel, el dataset de Kaggle y las 2 pestañas del tablero.
- **Rótulos legibles:** ningún rótulo de los gráficos ni de las figuras del cuaderno queda pisado por una barra o una línea; ningún número ni palabra queda partido en dos líneas en las tablas de los documentos.
- **Sitio, pantallas:** la segunda columna de las tablas se lee completa en el celular, el botón «Contacto» no sale de la pantalla en anchos intermedios, toda tabla que se desliza lo avisa y el borde de las etiquetas de la tabla de validación no cruza su texto.
- **Sitio, uso:** la búsqueda encuentra «Perú» al escribir «peru»; los niveles de experiencia se ordenan por su número («2 a 4 años» antes que «10+ años»); al cerrar un gráfico ampliado, el teclado vuelve a ese gráfico, y cada gráfico se anuncia con su nombre a los lectores de pantalla.
- **Excel del tablero:** las columnas se abren con el ancho de su contenido y el encabezado queda fijo. Los datos no cambian.
- **Documentos:** los títulos tienen estilo de título (arman el panel de navegación de Word), el idioma es español y cada sección lleva sus fuentes.
- **Tablero de Tableau Public:** el celular recibe el tablero completo (antes, un diseño recortado); la línea de la meta del 20% no cruza ningún porcentaje, y las descripciones emergentes dicen los montos con su moneda, sin campos internos.
- **Portada del dataset en Kaggle:** la genera el pipeline (`portada_kaggle_1600x800.png`) y nombra las 4 fuentes; antes omitía Data Science Salaries.

## [1.21.7] - 2026-12-16 — Salidas del cuaderno con «$», rótulos de los 7 países del mapa y eje sin selección en el tablero (auditoría de Antigravity de la versión 1.21.6)

### Corregido
- **Cuaderno (Jupyter y Kaggle):** la salida impresa de la celda 3 escribe «$680.000 CLP ($701 USD aprox., …)» como el resto del proyecto (antes «680.000 CLP (701 USD aprox., …)»). Las celdas de texto del cuaderno siguen escribiendo los montos sin «$» a propósito: en Kaggle el «$» abre una fórmula matemática (regla R95, ronda 21).
- **Tablero de Tableau Public, mapa de la pestaña 2:** los 7 países con N ≥ 30 muestran su rótulo; Uruguay ($6.416 USD) y Colombia ($2.500 USD) no lo mostraban porque chocaban con otros rótulos.
- **Tablero de Tableau Public, ejes seleccionados:** el eje de «Seniority por modalidad» (pestaña 2) y el de «Demanda vs adopción» (pestaña 1) se habían publicado seleccionados (franja celeste); ahora se publican sin selección.
- **Validador externo:** regla nueva R141 (las salidas impresas del cuaderno escriben los montos con «$»); falla 2 veces sobre la versión 1.21.6. Los rótulos y el eje del tablero se dibujan como imagen y ninguna regla puede leerlos: se revisaron a la vista en las 2 pestañas publicadas.

## [1.21.6] - 2026-12-14 — Mediana del INE en dólares enteros y rótulos de barras del tablero con moneda y % (auditoría de Antigravity de la versión 1.21.5)

### Corregido
- **Conversión a dólares del INE ESI 2025:** se escribe en dólares enteros en todo el proyecto. La mediana nacional decía «$701,18 USD» en los documentos 04, 05 y 06 y en una salida del cuaderno, y «$701 USD» en el README, el sitio y el gráfico 05; ahora todos dicen «$701 USD». La media del README pasa de «$992,93 USD» a «$993 USD».
- **Tablero de Tableau Public:** los rótulos de las barras dicen su moneda o su «%», igual que el resto del proyecto. «Salario mediano por tecnología» (pestaña 1) rotula «$2.925 USD» (antes «2.925»); «Bandas salariales por experiencia» (pestaña 2) rotula la mediana como «$7.500 USD» (antes «7.500»), y «Seniority por modalidad» rotula «43,7%» (antes «43,7»). Los valores no cambian.
- **Validador externo:** regla nueva R140 (la conversión a dólares de los ingresos del INE se escribe con un solo redondeo, en dólares enteros, en todo lo publicado); falla 11 veces sobre la versión 1.21.5. Los rótulos del tablero se dibujan como imagen y ninguna regla puede leerlos: se revisaron a la vista en las 2 pestañas publicadas.

---

## [1.21.5] - 2026-12-14 — Gráfico 07, versiones en Kaggle y tablero de Tableau (auditoría de Antigravity de la versión 1.21.4)

### Corregido
- **Gráfico 07 (evolución DSS 2020–2024):** el punto del año exploratorio dice su N real («N=28, explor.»), igual que el eje; antes decía solo «(N<30)».
- **Descripción del dataset en Kaggle:** un párrafo «Versiones» explica que la nota de cada versión del dataset dice a qué versión del estudio corresponden sus archivos, y que una versión del estudio que solo cambia textos, gráficos, el sitio o el tablero no crea una versión nueva del dataset.
- **Tablero de Tableau Public, pestaña 1:** las etiquetas de las barras llevan «%» y coma decimal fija; el rótulo «Meta 20%» ya no tapa la barra de SQL en Stack Overflow LatAm: la línea vertical se explica en el título del eje.
- **Tablero de Tableau Public, pestaña 2:** el subtítulo del gráfico de seniority dice «$975 USD» y «IC 95%: $500 USD a $1.600 USD», y los rótulos del mapa dicen «País: $… USD» (antes «US$…»); la leyenda «Nivel agrupado» se lee completa.
- **Validador externo:** regla nueva R139 (el rótulo de un punto exploratorio dice su N, la descripción de Kaggle explica las versiones y los textos del tablero no usan «US$»); falla 5 veces sobre la versión 1.21.4.

### Limitación conocida
- El editor web de Tableau Public no permite fijar el idioma del libro (solo Tableau Desktop): los separadores de los ejes del tablero siguen el idioma del navegador de quien lo mira.

---

## [1.21.4] - 2026-12-13 — Vista de celular del sitio (auditoría de Antigravity de la versión 1.21.3)

### Corregido
- **Menú en el celular:** en pantallas de hasta 600 px el menú muestra sus 6 secciones en dos líneas; antes era una sola fila que se deslizaba sin barra visible, cortaba «Recomendaciones» y dejaba «Descargas» y «Autor» fuera de la pantalla.
- **Tablas del explorador en el celular y la tableta:** cada tabla avisa encima que se desliza hacia el lado y deja fija su primera columna (país, fuente o grupo) mientras se desliza; en el celular el recuadro del explorador tiene menos margen interior para dar más ancho a la tabla.
- **Validador externo:** regla nueva R138 (en un celular de 375 px el menú se ve completo, las tablas anchas avisan que se deslizan y dejan fija su primera columna, y la página no se ensancha); falla 6 veces sobre la versión 1.21.3.

---

## [1.21.3] - 2026-12-13 — Auditoría independiente de la versión 1.21.2 (Antigravity)

### Corregido
- **Intervalos de confianza con su moneda:** cada extremo dice USD, «IC 95%: [$500 USD, $1.600 USD], concluyente» y «IC 95%: [$0 USD, $1.100 USD], no concluyente», en el README, el sitio, los documentos 04, 05 y 06 y la presentación; antes decían «[$500, $1.600]», que en Chile se lee en pesos. La media real de Stack Overflow de la tabla 0 del documento 04 también dice USD, como la media con duplicación de su lado.
- **Tamaños de muestra «N=…» sin espacios:** el README (en la presentación de las cuatro fuentes), el pie del gráfico 06 y el documento 03 los escribían «N = …».
- **Versión en el README:** el encabezado dice la versión del estudio y su fecha, con enlace a este registro, como ya lo hacían el sitio y el cuaderno.
- **Validador externo:** regla nueva R137 (extremos de los intervalos con su moneda, tamaños de muestra «N=…» sin espacios y versión del estudio en el README); falla 31 veces sobre la versión 1.21.2.

---

## [1.21.2] - 2026-12-12 — Auditoría externa de la versión 1.21.1

### Corregido
- **Todo monto dice su moneda:** las cifras oficiales traen, junto al texto de cada monto, su forma rotulada («… USD» o «… CLP»), y las plantillas de los documentos, el sitio, el README y el cuaderno la usan donde el monto no iba seguido de su moneda (países, «mediana … frente a …», percentiles, tendencias de Data Science Salaries). Los títulos de los gráficos 05 y 06, el indicador de Senior + Lead y los títulos de las diapositivas 5 y 6 también dicen USD.
- **Gráfico 02 con su N y su moneda:** cada burbuja dice su mediana y su N, el panel B tiene el eje «Mediana Salarial Mensual (USD)» y las leyendas dicen «Mediana de estas tecnologías: … USD».
- **Porcentajes redondeados una sola vez:** el mapa de calor (gráfico 03) calcula cada porcentaje desde su conteo y su denominador; antes volvía a redondear el porcentaje ya redondeado a 2 decimales y JavaScript en ofertas remotas sin país salía 18,4% donde los documentos y el sitio dicen 18,3%. La tabla de tecnologías del documento 04 da todos los porcentajes de demanda con 2 decimales, también el de TypeScript.
- **Intervalo en el límite:** las diferencias cuyo intervalo de confianza toca exactamente el 0 (Cloud frente a sin Cloud dentro de Senior + Lead) dicen «no concluyente, en el límite (el intervalo toca el 0)».
- **Salto de Senior + Lead sin mezclar alcances a escondidas:** el panel A del gráfico 04 y la diapositiva 4 dicen que el salto junta Chile Local y remotas sin país, y el pie da el salto solo de Chile Local.
- **Tamaño de empresa:** el grupo de 1 a 99 empleados de Stack Overflow se llama «Freelancer o pequeña (1-99)», porque incluye a los freelancers; así lo dicen los datos limpios, la consulta SQL, el diccionario de columnas y el gráfico 06.
- **Sensibilidad del piso salarial de Stack Overflow:** el documento 03 dice cuántos salarios quedan fuera con un piso anual más alto y cómo cambian las medianas de LatAm y Chile.
- **Adopción en Chile con intervalo de Wilson:** el gráfico 01 dibuja el intervalo de confianza al 95% de Wilson, que nunca baja de 0% (el margen simétrico bajaba de 0 en Databricks), y la tabla de tecnologías publica sus extremos junto con su N (`n_so_chile_total`).
- **Gráficos y presentación:** en el gráfico 06 el bigote de Uruguay es ámbar sobre su barra azul oscuro; en el gráfico 07 las series por tamaño se desplazan a los lados de cada año para que ningún punto quede tapado; las diapositivas recortan el título de la imagen para no repetirlo, y el pie de fuentes es más grande.
- **Pitch:** dice cuántos registros crudos se revisaron y cuántas ofertas, encuestados y registros se analizaron de cada fuente.
- **Data Science Salaries 2020–2024:** el Excel de Tableau Public y el tablero advierten que los salarios van en dólares nominales de cada año, sin ajustar por inflación, y que 2024 es un año parcial.
- **Tableau Public:** en la pestaña 1, «Salario mensual mediano por tecnología (USD)» muestra una columna N con los salarios válidos de cada barra; en la pestaña 2, el subtítulo de las bandas por experiencia dice que el salto de Get on Board junta Chile Local y remotas sin país y da el de Chile Local, y el texto de fuentes advierte que Data Science Salaries va en dólares nominales.
- **Licencias en Kaggle:** el dataset pasó a «Other (specified in description)» y su descripción da la licencia de cada grupo de archivos: ODbL 1.0 / DbCL 1.0 para los derivados de Stack Overflow y Data Science Salaries, los términos del INE para su CSV y los términos de la API de Get on Board para los agregados `gob_agregado_*`, que no se relicencian. También cita al Banco Central de Chile por las columnas en CLP, y cada URL suelta va seguida de un espacio para que Kaggle no meta un signo en el enlace. La página del dataset tiene las descripciones de columnas al día: la versión nueva las había asignado por posición y se corrigieron en el editor de Kaggle.
- **Reproducibilidad del cuaderno:** el kernel ya no hereda `MPLBACKEND=Agg` del entorno, y el pipeline se detiene si el cuaderno ejecutado trae menos figuras de las que su código muestra.
- **Repositorio:** `.gitignore` excluye `.claude/`, los entornos virtuales, `.ipynb_checkpoints/` y los archivos `.env`; `favicon.png` mide los 512×512 px que declara el sitio (pesa 227 KB, antes 576 KB). Las copias de los datos en `descargas/` y de los documentos en `scripts/plantillas/` son intencionales: las primeras son lo que se descarga y las segundas las plantillas que llenan los generadores.
- **Validador externo:** reglas nuevas R135 (porcentajes del mapa de calor redondeados una sola vez desde su conteo) y R136 (licencia de cada archivo del dataset de Kaggle, URL de su descripción seguidas de un espacio y cuaderno con todas sus figuras); las dos fallan sobre la versión 1.21.1. R125 ahora exige la moneda de todo monto dentro de una frase, salvo los que su contexto ya rotula (ticks, celdas de una columna en USD, etiquetas cortas de un gráfico en USD, extremos de un intervalo, «US$»). R16 dice «no verificable» en un clon limpio, porque el informe de correcciones no se versiona; R100 exige la licencia «other»; R115 reconoce el N del intervalo de Wilson, y el resumen de R13 ya no nombra un commit que no existe.

---

## [1.21.1] - 2026-12-11 — Ajustes de la auditoría independiente con otro modelo y de su revisión

### Corregido
- **Monedas y tamaños de muestra rotulados:** en el README, la media del INE dice «$962.945 CLP = $992,93 USD» (antes el segundo monto no decía su moneda); en el sitio, la tarjeta del INE dice «$962.945 CLP media», la columna de la matriz de países «Mediana CLP (Ref. $969,80 CLP/USD)», el piso salarial «USD/mes», el rango de Stack Overflow «USD/año» y la diferencia asociada a Cloud «USD». En el cuaderno, la mediana de Stack Overflow Chile lleva su tamaño de muestra como «(N=46)» (antes «(46)»). En los documentos .docx, el dólar observado se escribe «$969,80 CLP/USD», los montos del INE dicen «CLP» y su equivalente «USD» (también en las conversiones «$680.000 CLP = $701,18 USD» de los documentos 04, 05 y 06), los montos que van en una oración con pesos o una conversión, los montos por período, los rangos y las diferencias en dólares dicen «USD», incluidas las medianas, p25 y p75 de Get on Board de los documentos 04 y 06 («la mediana salarial es $2.250 USD en Semi-Senior») y la tendencia de Data Science Salaries de los documentos 04, 05 y 06 («subió de $9.917 USD en 2020 a $12.500 USD en 2023»), las columnas de medias del documento 04 dicen «USD» en el encabezado, y los tamaños de muestra van como «N=…» («(LatAm N=3.074, Chile N=133)», «7 países LatAm (N ≥ 30)», «(N=133 en Chile)»), también en los gráficos 03 («GOB Chile Local (N=401)») y 05 («$3.800 USD (N=62) vs. Chile Local $2.825 USD (N=58)»); el SOW titula «Ventana de Recolección y las 4 Fuentes». En Tableau Public, el subtítulo de «Bandas salariales P25-P75 por experiencia» (pestaña 2) dice «…sube de $2.100 a $3.375 USD (+60,7%)»; el libro se volvió a publicar solo con ese cambio y su captura se actualizó. R125 lee también esos textos capturados de Tableau y trata como suelta una mediana escrita «la mediana … es $x» o «subió de $x».
- **Hojas del tablero en el documento 05:** la tabla «Hoja del Archivo Excel» decía que hojas que el tablero no usa (P4_Tamano_DSS, P1_Tecnologias, P3_Modalidad_INE, SO_Paises_LatAm_N30 y Q13_Categorias_GOB) lo «alimentaban». Ahora la plantilla describe solo el contenido de cada hoja y el generador antepone su rol leyendo `scripts/tableau_fuentes_de_datos.json`: «Fuente de datos del libro publicado en Tableau Public.» para las 5 hojas que usa y «Hoja de consulta (el libro publicado en Tableau Public no la usa).» para las demás («Tabla complementaria» es el nombre de una tabla que sí está en la pestaña 2). La descripción de las dos pestañas también sale de un archivo: el generador la arma con los títulos que muestran sus vistas públicas (`scripts/tableau_textos_publicados.json`); antes ponía la Tabla Complementaria en la pestaña 1 y nombraba un «Visual 07 Serie DSS» que el libro no tiene. La frase «($2.250 USD mediana)» de los documentos 04 y 06 pasó a «(mediana de $2.250 USD)». El documento 06 dice que el mapa de LatAm se construye con Mapa_LatAm_19_Paises (antes nombraba SO_Paises_LatAm_N30).
- **Enlaces del CHANGELOG:** dos URL de las entradas 1.14.0 y 1.17.0 ya no terminan en una coma o un punto pegados, que el visor de GitHub metía dentro del enlace, y la entrada 1.14.0 cita el sitio de Get on Board entre paréntesis.
- **Gráficos:** ninguna etiqueta queda pegada a un marcador de otra serie, tapa en parte una barra, cruza el bigote de una barra de error o, en un gráfico de barras, cruza una línea de referencia; y una etiqueta de serie sin línea guía queda más cerca de su propio punto que de cualquier marcador de otra serie. En el gráfico 01, cada etiqueta de barra queda del lado de la meta del 20% en que está su valor (antes «17,2%», «17,1%» y «6,8% (±4,3 pp)» pasaban a la derecha de la meta). El generador mide marcadores (también los puntos de dispersión), barras, bigotes y líneas de referencia (también en las dispersiones), los evita al ubicar las etiquetas, se detiene si algo no se cumple y registra lo que midió en el manifiesto de gráficos. En el gráfico 07, la etiqueta «$9.917 (N<30)» va a la izquierda de su punto, lejos del triángulo de Empresas Grandes 2020; en el gráfico 01, las etiquetas de Stack Overflow Chile van a la derecha de la barra de LatAm de su fila; las de demanda de Get on Board que no caben antes de la meta van en blanco dentro de su barra y la de Oracle, sin recuadro, justo después de su bigote; en el gráfico 02, ninguna etiqueta tapa la meta ni las medianas punteadas (las que no caben junto a su burbuja van con línea guía y, si hace falta, con el nombre en dos líneas); en el gráfico 04, la etiqueta de 2-4 años va sobre su banda, del lado izquierdo de la mediana de Chile como su valor, y el rótulo de esa mediana ya no tapa la barra de 5-9 años; en el gráfico 06, cada rótulo va a 7 pt de la tapa de su intervalo. El generador fija el dibujo de Matplotlib en Agg: con el dibujo nativo de macOS el generador se detenía. Los gráficos de esta versión se generaron en macOS; no se comprobó que salgan idénticos en Linux.
- **Sitio:** los nombres de los documentos .docx de las tarjetas de fase solo se cortan en sus guiones bajos, nunca a mitad de palabra; los botones «Exportar» del explorador quedan deshabilitados cuando la búsqueda deja 0 filas; el azul de los botones con texto blanco pasó de #1A73E8 a #1967D2 (contraste 5,37:1, antes 4,51:1), también en sombras y fondos, y el naranja de los textos de acento de #D55E00 a #EE7A2A (6,30:1 sobre el fondo, antes 4,59:1).
- **Excel de Tableau Public:** la hoja LEEME_Poblaciones nombra las 5 hojas que el libro publicado en Tableau Public usa como fuentes de datos (Mapa_LatAm_19_Paises, P1_Tecnologias_Largo, P2_Experiencia, Q11_Tech_vs_Salario y Q12_Seniority_Largo, revisadas en su editor) y presenta las demás como tablas complementarias; antes decía que el tablero usaba P4_Tamano_DSS, que no está entre sus fuentes. Esas hojas quedaron registradas en `scripts/tableau_fuentes_de_datos.json`.
- **Validador externo:** reglas nuevas R124 a R134; cada una falla sobre la versión 1.21.0, salvo R134, que vigila dos frases que aparecieron al corregir esta misma versión y que no existían en la 1.21.0: referencias presentes para las reglas que usan un archivo de datos o de referencia (R124; R33 y R37 siguen comprobando por su cuenta si existen sus archivos; las que git no versiona fallan como «no verificables sin el archivo privado»); montos con su moneda y N rotulado en el sitio, el README, el cuaderno, los documentos (tablas incluidas) y los textos de los gráficos (R125); URL sin puntuación pegada en todo texto versionado (R126); etiquetas sin tocar marcadores (R127); botones, nombres y margen de contraste del sitio (R128, que falla si no encuentra los 6 nombres de documentos); hojas reales del tablero en los documentos (R129); comprobación de barras, bigotes, líneas de referencia y marcadores registrada en el manifiesto (R130); sin restos del azul viejo en el sitio (R131), la entrada actual del CHANGELOG nombra cada regla nueva (R132); los documentos describen las pestañas del tablero con los títulos de sus vistas públicas (R133), y no traen «USD mediana» ni dos «:» en el rol de una hoja (R134). R62 toma la referencia versionada de las hojas del tablero y falla si falta (antes aprobaba sin decirlo), y R121 reconoce también un conteo chico de salarios de Get on Board escrito tras una coma, como en los CSV, o con hasta tres palabras entre «salarios» y la fuente, y revisa los cuadernos.

---

## [1.21.0] - 2026-12-08 — Cuarta auditoría de cierre independiente

### Corregido
- **Banco Central de Chile citado donde se convierte moneda:** el registro único de fuentes reconoce los textos que convierten entre CLP y USD («~X CLP», «CLP/USD», «Ref. CLP», el tipo de cambio con su valor o referencia, un monto en CLP junto a uno en USD, montos en pesos escritos en palabras, «$680.000 / $701,18» y el valor del dólar observado, leído de las cifras), no la palabra «CLP» suelta ni la mediana propia del INE. Con eso el README (P2), los documentos 01 (§7, que escribe «USD/CLP», y §9), 02 (§5) y 04 (resumen) y el cuaderno (celdas de texto y la salida de la celda que convierte la mediana del INE) citaron al Banco Central con su enlace. En el explorador del sitio, el renglón de fuentes de las pestañas «Matriz N ≥ 30», «Bandas» e «Integridad» pasó a sumar las fuentes de la columna `fuente_url` de las filas que dibuja cada pestaña: la matriz cita Stack Overflow y el Banco Central y dejó de citar Get on Board, que no aporta datos a esa tabla. Las descripciones de columnas del dataset que usan el dólar observado citan al Banco Central con su enlace.
- **Sin intervalos de confianza con N < 30:** las comparaciones «AWS / Microsoft Azure / Google Cloud − SQL» dentro de Senior + Lead tienen un grupo con N < 30, y desde esta versión publican solo la diferencia observada, como exploratoria, sin intervalo ni lectura concluyente (celdas vacías explicadas en `celdas_vacias.json`, `LEEME_Celdas_Vacias.md` y las descripciones de columnas del dataset; columna `metodo`: «No se calcula: N < 30», el mismo motivo de la matriz de países), en las dos tablas del repositorio, el ZIP, el paquete del dataset, el JSON de la fase 4 y la tabla del cuaderno, que muestra el motivo en lugar de una celda vacía. La diferencia Cloud − sin Cloud (N = 59 y 61) conservó su intervalo. El README (§5) y el documento 04 hablan de «el intervalo» en singular, la diapositiva 5 del documento 05 habla de Cloud en conjunto con su intervalo, y la viñeta del documento 06 de «una diferencia».
- **Enlaces legibles en el sitio:** una regla única da el color de enlace del tema a todo enlace de texto del contenido, también ya visitado, sin tocar los botones ni las tarjetas con clase propia (antes 17 enlaces salían con el azul por defecto del navegador sobre fondo oscuro). Los contadores de la pestaña activa del explorador y los números de las fases quedaron con contraste suficiente. Dos enlaces que mostraban la URL seguida de un punto muestran ahora el nombre de la fuente, y el buscador y el selector del explorador ya no se salen de su panel en el celular.
- **Filtros del explorador:** el filtro de fuente de las bandas ofrece solo las fuentes que tienen filas (las opciones se crean desde los datos; desapareció la opción de Data Science Salaries, que dejaba la tabla vacía), y si una búsqueda deja una tabla sin filas el sitio lo avisa y no descarga un archivo vacío.
- **Redacción estadística:** el título de la diapositiva 9 dice «Chile ($3.064) no muestra diferencias concluyentes con Argentina, México y Colombia» (antes «no se Diferencia»); lo mismo el subtítulo del gráfico 06, su texto alternativo en el sitio y el documento 04.
- **Licencias:** `DATA_LICENSES.md` se genera desde el registro de fuentes (antes estaba escrito a mano, decía «4 fuentes» y no daba el enlace de Stack Overflow, el INE ni el Banco Central). Ese archivo y `LEEME_Licencias.txt` resumen las condiciones (a), (d), (e) e (i) de la sección 7.1 de los términos de Get on Board y explican que los archivos `gob_agregado_*` son agregados calculados por el autor con un corte fijo (2026-11-10), no anuncios ni Datos Públicos de la API, por lo que no se refrescan cada 24 horas (es la lectura del autor, no una autorización de Get on Board). También dicen, como el cuaderno, que la licencia MIT cubre solo el código del repositorio y que la copia del cuaderno en Kaggle queda bajo la licencia que Kaggle asigna (Apache 2.0).
- **Mismo renglón de fuentes:** las celdas de texto del cuaderno usan el renglón del README (Stack Overflow con su licencia) y las celdas de código toman sus citas del registro. Cada sección del README cita también las fuentes de los gráficos que muestra (§5 cita Stack Overflow por el gráfico 02). Los pies de los gráficos, la presentación y los documentos citan Get on Board con el crédito del registro («API pública, corte 2026-11-10»).
- **Imagen de portada y presentación:** el pie de `og_image` cita Stack Overflow con su licencia, se lee mejor (gris claro sobre el azul) y la tarjeta de Senior + Lead dice «N=». En la presentación, el texto naranja y verde azulado sobre fondo claro, y en los gráficos 01, 04 y 06 el texto naranja, usan tonos más oscuros del mismo color (contraste de al menos 4,5:1). El PDF declara título, autor y asunto, y el Excel de Tableau declara su autor.
- **Cuaderno:** la tabla de control JOIN 1:N rotula sus columnas como `encuestados_con_salario_valido` y `filas_tecnologia_de_esos_encuestados`.
- **Paquete del dataset de Kaggle:** la descripción del dataset usa «;» entre las dos oraciones sobre los grupos chicos; la licencia del paquete pasó a la opción «DbCL-1.0» (base de datos ODbL 1.0, contenidos DbCL 1.0, como las fuentes); la descripción del archivo de diferencias dice que el intervalo solo se calcula con N ≥ 30 en ambos grupos, y la columna `concluyente` sigue declarada como booleana.
- **Validador externo:** reglas nuevas R114 a R123; cada una falla sobre la versión 1.20.0, salvo R121, que solo corre cuando se pide de forma explícita. Ajustes: R81 y R102 usan el patrón nuevo del Banco Central, R100 exige la licencia «DbCL-1.0», R108 acepta la URL de los términos de Get on Board, R01 regenera `DATA_LICENSES.md`, R72 acepta «sección 7.1» junto a esa URL, R91 ya no busca texto dentro de las imágenes del cuaderno, y las reglas que solo corren a pedido se informan como omitidas cuando no se piden.

---

## [1.20.0] - 2026-12-07 — Tercera auditoría de cierre independiente

### Corregido
- **Enlaces de la procedencia en Kaggle:** la forma «Nombre (URL), crédito» de la versión 1.19.0 dejaba un «)» pegado a la URL y Kaggle lo metía dentro del enlace (daban error 404). Ahora toda cita en texto plano tiene una sola forma, «Nombre: URL (crédito)», con la URL siempre seguida de un espacio, y la arma una sola función usada por Kaggle, los documentos, los pies de los gráficos, la presentación, el manifiesto de gráficos, el Excel y el LEEME de licencias (la imagen de portada del sitio y el cuaderno escriben la misma forma). Toda fuente lleva crédito (también el INE y el Banco Central), así ninguna cita termina en la URL desnuda. La generación de los documentos, la procedencia, el LEEME y los textos de los gráficos se detiene si una URL trae puntuación pegada, y el validador revisa además el Excel, la presentación y las salidas del cuaderno. Las URL ya no se cortan entre líneas en los gráficos y la presentación.
- **Conteo chico de Get on Board:** la matriz de validación publicaba cuántos salarios de Get on Board se anularon (un número menor que 5), y la versión 1.19.0 lo había agregado a las cifras públicas. Ahora dice «menos de 5» y el número queda interno, como exige la regla de no publicar conteos de 1 a 4 de Get on Board.
- **Banco Central de Chile:** la fila de coherencia de la matriz de validación, el README (P3), el Excel y las plantillas citan el Dólar Observado con el enlace completo del Banco Central. La procedencia de Kaggle también lo cita.
- **Licencias junto a los datos:** el ZIP de datos y la carpeta de descargas traen `LEEME_Licencias.txt` (fuente, enlace, crédito y licencia de cada conjunto de datos), el Excel de Tableau trae una línea de licencias y la tarjeta del CSV de Stack Overflow en el sitio dice su licencia.
- **Descargas del explorador idénticas a lo publicado:** las tres descargas bajan el CSV publicado y copian sus líneas tal cual (sin BOM); con un filtro, copian el encabezado y las filas elegidas en el orden del archivo.
- **Sitio:** las imágenes, el JSON del explorador, el CHANGELOG y el script de limpieza llevan la versión (`?v=`), para que el navegador no muestre una copia vieja. El rótulo «Variable Confusora Descubierta» pasa a «Posible variable de composición», que no afirma causa.
- **Excel de Tableau:** la hoja `LEEME_Poblaciones` explica que `P4_Tamano_DSS` conserva su nombre porque el tablero la usa, y qué contiene. La sección de celdas vacías se numera a continuación de las reglas (antes tenía un número fijo).
- **Diccionario de columnas de Kaggle:** se quitó un texto viejo de `fuente_url`.
- **Validador externo:** reglas nuevas R108 a R113 (cada una falla sobre la versión 1.19.0); R107 acepta solo «menos de 5» como exclusión sin número y R61 también busca «salarios».

---

## [1.19.0] - 2026-12-07 — Segunda auditoría de cierre independiente

### Corregido
- **Enlaces de la procedencia en Kaggle:** los 4 enlaces de la sección «Sources» llevaban un «;» pegado que Kaggle metía dentro del enlace (daban error 404). Ahora toda cita en texto plano sale de una sola función con la forma «Nombre (URL), crédito», sin puntuación pegada a la URL, en Kaggle, los documentos, las figuras, la presentación, el cuaderno y DATA_LICENSES.md; la descripción de la columna `fuente_url` une los enlaces con «y».
- **Descargas del explorador del sitio:** la Matriz de Validación se bajaba sin `fuente_url` y las bandas sin el Banco Central, porque el explorador usaba las filas anteriores al sellado de fuentes. Ahora el explorador usa las mismas filas publicadas en `descargas/` (mismas columnas, valores y fuentes).
- **Formato de las tablas:** las banderas `cumple_n30` de las consultas SQL se escriben True/False (no 0/1); los montos en CLP y los conteos enteros ya no llevan «.0», también en los datos fila a fila (sin cambiar ningún valor); las tablas `sql_q14*` ya no publican la columna `media_mensual_usd` vacía en todas las filas.
- **Matriz de validación:** la fila de rango dice cuántos salarios de Get on Board se anularon por estar bajo el piso.
- **Bandas del explorador:** el grupo sin mediana publicada (N < 15) ya no aparece como «Base Inicial»; la base de los saltos es el primer grupo con mediana.
- **Adopción en Stack Overflow:** el sitio, el README y el cuaderno dicen que los porcentajes se calculan sobre todos los encuestados, incluidos los que no marcaron tecnologías.
- **Kaggle:** la metodología dice que los grupos con N < 15 publican solo su N. **Tableau:** el intervalo de la diferencia Senior + Lead dice que es concluyente.
- **Validador externo:** reglas nuevas R105 a R107 (cada una falla sobre la versión 1.18.0).

---

## [1.18.0] - 2026-12-02 — Auditoría de cierre independiente

### Corregido
- **Atribución de Data Science Salaries:** el archivo crudo del estudio es el dataset de Kaggle «Data Science Salaries 2024» de Sazidul Islam (mismas 11 columnas y mismas 6.599 filas por año), que compila datos de ai-jobs.net y se publica con licencia ODbL 1.0 / DbCL 1.0. La versión 1.17.0 lo atribuía al repositorio CC0 de foorilla, que es otro archivo. Ahora el registro único de fuentes guarda nombre, enlace, autor y licencia, y el sitio, el README, los documentos, la presentación, las figuras, el cuaderno, las tablas, el Excel, Kaggle y Tableau citan la fuente correcta. Los archivos derivados se comparten con la misma licencia ODbL 1.0.
- **Explorador del sitio:** un dato vacío se mostraba como «$0» (grupo Junior + Trainee de Chile Local, N=14) y el intervalo faltante de los países exploratorios decía «N < 5» (el motivo es N < 30). Ahora cada fila trae el motivo de cada vacío, calculado con las reglas N ≥ 15 y N ≥ 30, y el sitio lo muestra en vez del monto. Las tres descargas CSV del explorador salen de una sola función que copia las columnas publicadas (con `fuente_url`) y deja vacío lo vacío (antes escribía «[0 - 0]» o «null»).
- **Redondeo único también en los textos:** el gráfico 02 truncaba los montos (`int()`) en vez de redondearlos ($2.683 en vez de $2.684), y varios textos usaban el formato «:.2f» de Python, que redondea al par. Ahora todo número escrito pasa por `dinero()` o `numero()` (mitad hacia arriba).
- **Tablas públicas:** la misma columna se escribe igual en todas las tablas (montos en CLP y conteos sin decimales; porcentajes y montos en USD con hasta 2 decimales). La tabla de tamaño de empresa ya no trae filas de Data Science Salaries de todas las residencias, que contradecían el alcance «solo EE.UU.»; ahora se llama `resumen_p4_tamano_empresa_so.csv`.
- **Lecturas de los intervalos:** cada diferencia con IC 95% lleva su lectura («concluyente» / «no concluyente») en la propia cifra, y todas las piezas la escriben junto al intervalo (el cuaderno daba la diferencia Cloud sin decir que no es concluyente).
- **Respuesta a P3:** el sitio, el README, el cuaderno y el documento 06 dan la mediana de cada modalidad (presencial, híbrido, remoto local y remoto total) con su N.
- **Fuentes con enlace también en el README y los documentos:** cada sección que nombra una fuente termina con su renglón de fuentes con enlace, como los bloques del sitio y las celdas del cuaderno.
- **Sitio:** la tarjeta de Data Science Salaries explica que el análisis usa solo los residentes en EE.UU.; todos los enlaces internos usan la misma versión (`?v=`).
- **Validador externo:** reglas nuevas R96 a R104 para que nada de esto se repita (cada una falla sobre la versión 1.17.0).

---

## [1.17.0] - 2026-12-01 — Sexta auditoría independiente

### Corregido
- **Fuentes con enlace en cada bloque:** el sitio daba cifras de Stack Overflow, INE y Data Science Salaries sin enlazar su fuente, varias tablas públicas no tenían columna `fuente_url` (o ponían Get on Board en filas con datos de otra fuente) y el cuaderno citaba datos sin su enlace. Ahora hay un registro único de fuentes: cada bloque del sitio y cada celda de texto del cuaderno llevan un renglón de fuentes generado a partir de lo que nombran, y cada fila de cada tabla pública y de cada hoja del Excel trae en `fuente_url` los enlaces de todas las fuentes de sus datos. El pipeline se detiene si una tabla no permite saber de qué fuente vienen sus datos.
- **Data Science Salaries:** la página ai-jobs.net/salaries/ ya no lleva al dataset; el enlace pasa a ser el repositorio oficial de su editor (https://github.com/foorilla/ai-jobs-net-salaries con licencia CC0).
- **Presentación y figuras:** en la diapositiva 8 el pie de fuentes quedaba bajo el gráfico. Ahora el pie se mide antes de pegar el gráfico, y el control de solapes trata cada gráfico pegado como obstáculo, detiene el pipeline si un texto se sale del borde (el subtítulo de la imagen para redes se cortaba) o si una figura nombra una fuente sin su enlace. En el gráfico 02, la línea guía de Azure pasaba bajo la etiqueta de Google Cloud: las etiquetas ya no pueden quedar más cerca de otra burbuja ni sus líneas cruzar otra burbuja u otra etiqueta, y el pie declara las burbujas superpuestas.
- **Sitio:** la tarjeta «+60,7%» tenía un enlace dentro de otro y se partía; la respuesta a P3 ahora compara con el INE; el explorador decía «7 Validaciones» (son 6) y atribuía los tipos de validación al Curso 4 (son del Curso 5, Módulo 4); el código ya no usa «tlc» en ningún nombre; se enlaza también la pestaña 2 de Tableau.
- **Cifras:** un solo redondeo (mitad hacia arriba) en todo el pipeline, para que la misma mediana no aparezca como 3.063,54 en unas tablas y 3.063,55 en otras; las brechas contra el INE llevan siempre 1 decimal; los JSON públicos son JSON estricto (sin `NaN`); los números de 4 o más cifras llevan punto de miles también en las tablas del cuaderno.
- **Tamaño de empresa (P4):** el gráfico 06 marca los 3 grupos de la respuesta escrita (pequeñas, medianas y grandes) sobre los 9 tramos, y el Excel de Tableau trae la hoja P4_Tamano_Empresa_SO.
- **Documentos:** el documento 05 nombra las pestañas de Tableau como están publicadas y describe el Visual 06 como es; los documentos 04, 05 y 06 y el README ya no dicen que Argentina, México y Colombia no difieren entre sí (solo se calcularon sus diferencias con Chile); el documento 02 ya no revela a qué hora se publicaron ofertas; cada fase lleva los mismos cursos en el sitio, el SOW, los encabezados y la bitácora, y la bitácora quedó en orden de fechas. La descripción de la matriz en Kaggle dice que la mediana, p25 y p75 se publican para los 19 países y el IC 95% solo para los que cumplen N ≥ 30.
- **Cuaderno en Kaggle:** los montos escritos con signo de dólar se mostraban como fórmula matemática; ahora se escriben con la moneda en palabras (por ejemplo «680.000 CLP / 701 USD»).
- **Validador externo:** reglas nuevas R81 a R95 para que nada de esto se repita.

---

## [1.16.0] - 2026-12-01 — Cuarta y quinta auditoría independiente

### Corregido
- **Preguntas, pitch y agenda únicos:** las preguntas P1 a P4 tenían otra redacción en la sección de hallazgos del sitio y en el documento 01, y el documento 06 no las traía; ahora son idénticas en todas sus apariciones. El pitch también está en el cuaderno, y la agenda de 30 minutos (títulos, duración y diapositivas) sale de una sola fuente para el PDF, el documento 05 y el sitio.
- **Respuestas completas:** la respuesta a P2 dice en qué tramo de experiencia ocurre el mayor salto de Stack Overflow LatAm, y la de P4 cubre el tamaño de empresa (antes solo países y la serie de EE.UU.).
- **Clasificación geográfica:** el documento 01 decía que Chile Local incluía las ofertas remote_local y que las remotas eran «aplicables desde Chile»; Chile Local son las ofertas cuyo campo countries incluye Chile y la API no indica si las remotas admiten residentes en Chile.
- **Afirmaciones falsas o sin respaldo:** la descripción del gráfico 02 y del mapa de calor (citaba JavaScript entre las destacadas de las remotas), el porcentaje de Senior o Lead de Remoto Local usado como si fuera de todas las remotas, la «anonimización» que no se hizo, el ROCCC del sitio distinto del documento 02, el piso de 500 USD presentado como legal, el Curso 7 atribuido a Python (enseña R), los pros y contras del documento 06 sin cálculo, superlativos y textos alternativos que describían otro gráfico.
- **Regla N ≥ 30:** ya no se liga al Teorema del Límite Central en ninguna pieza; la matriz de países se llama Matriz_N30_19_Paises_LatAm.csv y ninguna columna ni clave pública dice «tlc».
- **Matriz de validación:** ahora tiene los 6 tipos de validación del Curso 5 (tipo, rango, restricción, coherencia, estructura y código), igual que el documento 03.
- **Gráficos y presentación:** el título del eje X y los rótulos de columna se montaban sobre el pie de fuente; el área de cada gráfico se ubica ahora sobre el pie medido y el pipeline se detiene si un texto de un PNG o de una diapositiva se monta sobre otro. Cada diapositiva lleva el enlace de cada fuente que nombra, y la portada trae el enlace al tablero de Tableau.
- **Reproducibilidad:** el script de la fase 5 fallaba con pandas 3.0.5 (la versión fijada); las piezas se regeneraron con las versiones exactas de requirements.txt y el README pide Python 3.11 o superior.
- **Formato y redacción:** números con punto de miles y coma decimal en las salidas del cuaderno y en el árbol del README, «≥» en lugar de «>=», nombre completo del autor, «autorreportado», fechas de la bitácora según el cronograma del SOW y metadatos de Kaggle que describen los enlaces que de verdad trae cada archivo.
- **Validador externo:** reglas nuevas R73 a R80 para que nada de esto se repita.

---

## [1.15.0] - 2026-11-29 — Regla única de publicación de Get on Board y hallazgos de auditoría independiente

### Cambiado
- **Regla única de publicación de Get on Board:** Se estandariza la regla única de publicación para todos los artefactos públicos (repositorio, sitio web, descargas, explorador interactivo, Excel de Tableau, ZIP, documentos .docx, PDF y paquete de Kaggle): solo niveles agrupados («Senior + Lead» y «Junior + Trainee + Semi-Senior» en general; «Junior + Trainee», «Semi-Senior» y «Senior + Lead» en Chile Local), supresión de estadísticas numéricas para grupos con N < 15, eliminación de valores mínimos y máximos en Get on Board, y agregado obligatorio de `fuente_url` (https://www.getonbrd.com).
- **Tablas internas y trazabilidad:** Las tablas detalladas con niveles desagregados y grupos reducidos se conservan exclusivamente en `04_Fase_Analizar_Analyze/resumenes_internos/` para reproducibilidad interna sin publicación externa.
- **Validador externo:** Implementación y cumplimiento de las reglas R49 a R72 para auditoría independiente.

### Corregido
- **Documentos .docx y resumen de la fase 3:** todavía mostraban conteos de Get on Board por niveles de seniority que la regla no permite publicar, y una cifra de las ofertas remotas con la que se podía deducir un grupo muy pequeño; ahora solo muestran los grupos de la regla única de publicación. También se quitaron los títulos de dos ofertas puntuales.
- **Cifras escritas a mano:** los documentos traían conteos tecleados (algunos desactualizados, como el inventario de archivos limpios o el rango salarial de Stack Overflow) y conteos escritos en palabras; ahora todos salen de las cifras oficiales. Se corrigió «47 categorías tecnológicas» (son 37 tecnologías en Get on Board y 110 en Stack Overflow) y el salto de Semi-Senior a Senior + Lead en Chile Local que aparecía con la cifra de otro grupo.
- **Datos truncados:** el punto 11 de la lista de verificación ahora describe la verificación que de verdad se hace (la descarga recorre todas las páginas de la API y la limpieza exige identificadores únicos).
- **Sitio:** dos enlaces a la fuente estaban ocultos; ahora la fuente se ve en cada sección.
- **Gráficos:** los ejes salen de los datos (la barra de JavaScript se cortaba) y las etiquetas ya no se tapan entre sí.
- **Auditoría independiente:** ya no se publican promedios de Get on Board (sumando y restando promedios de grupos que se solapan se deducía el de un grupo pequeño), ni conteos de menos de 5 ofertas por tecnología y alcance, ni datos que permitan reconocer al empleador que más publica.
- **Excel de Tableau:** vuelve a calcularse desde los datos y cada hoja trae su fuente con enlace.
- **Documentos y presentación:** se corrigieron cifras de tablas (porcentajes de Python, categorías de las nubes, medianas en CLP, celdas sin cifra), la descripción de la serie de Data Science Salaries (subió hasta 2023 y bajó en 2024), afirmaciones sin respaldo en el código, el porcentaje de ofertas que declara sueldo y la numeración de diapositivas. El plan de acción es el mismo en el sitio, el README, el documento 06 y la presentación.
- **Segunda auditoría independiente:** se quitaron de lo público la demanda «sin el empleador que más publica» (con sus porcentajes se reconstruía cuántas ofertas publica por tecnología), el número de ofertas con sueldo antes de anular (deja deducir un grupo pequeño) y, del resumen de la fase 3, el rango de sueldos y los conteos de menos de 5 ofertas. La regla N ≥ 30 ya no se presenta como «muestra representativa», la diferencia de Cloud ya no se lee como hallazgo y el cuaderno de Kaggle tiene el mismo plan de acción y la fuente con enlace.
- **Tercera auditoría independiente:** el plan de acción de la presentación ahora se copia de la tabla del README (antes la meta de cobertura curricular decía otra cosa); la regla N ≥ 30 se describe como regla práctica del curso en todos los documentos, el sitio, el cuaderno y la presentación (no como garantía de representatividad); los intervalos bootstrap se describen como remuestreo independiente de cada grupo y avisan cuando los grupos comparten ofertas; el estado frente a la meta del 20% sale de la misma consulta SQL en el documento 04, los CSV y el Excel; la recomendación de nube sigue el orden de la demanda (AWS, después Google Cloud y Azure); las preguntas P1 a P4 y el pitch son los mismos en el sitio, el cuaderno y el documento 06; se quitaron la fecha y hora exacta de ofertas individuales, una afirmación causal no calculada, respaldos no verificados, los promedios de Get on Board del ejemplo de duplicación 1:N y los conteos chicos por tecnología que quedaban en el resumen JSON de la fase 4; las listas de países y categorías salen de los datos; los montos redondean la mitad hacia arriba (p75 − p25 cuadra con la amplitud); los gráficos con datos de Stack Overflow llevan su enlace; y ninguna tabla muestra «nan». Regla nueva R72 para que esto no se repita.
- **Reproducibilidad:** el README explica que las ofertas de Get on Board se descargan de nuevo (no se redistribuyen) y que esa descarga no reproduce exactamente las cifras del estudio.

---

## [1.14.2] - 2026-11-28 — Nombres de archivo completos en las tarjetas

### Corregido
- **Tarjetas del sitio:** en la sección de Metodología, tres nombres de documento largos (por ejemplo 05_Diseno_Visual_Tableau_y_Presentacion.docx) quedaban cortados en el borde de la tarjeta, en el celular y también en el computador, porque esas etiquetas no podían partir la palabra. Ahora la parten cuando no cabe. Además, en pantallas de 320 px la columna de texto de un hallazgo no encogía y perdía unos píxeles en el borde; las tarjetas que recortan lo que sobra ahora dejan encoger su contenido. Se comprobó en anchos de 320 a 1400 px que ninguna tarjeta corta texto y que el resto del sitio no cambia.
- **Validador externo:** regla nueva R48 para que esto no se repita.

---

## [1.14.1] - 2026-11-28 — Sitio sin desborde en el iPhone

### Corregido
- **Sitio en el celular:** la versión 1.14.0 decía haber corregido el desborde horizontal, pero en el iPhone la página seguía corriéndose hacia el lado (franja oscura a la derecha y el cartel «Analista de datos» fuera de lugar). Safari no respeta el recorte horizontal del cuerpo de la página, así que cualquier elemento más ancho que la pantalla ensancha toda la página. Había dos causas: una ruta de archivo larga sin espacios en el aviso del explorador de datos y grillas cuyas columnas pedían un ancho mínimo fijo (hasta 340 px). Ahora el texto largo se corta al borde de la pantalla y ninguna grilla pide columnas más anchas que la pantalla. Se comprobó en anchos de 320 a 430 px que la página mide exactamente el ancho de la pantalla.
- **Validador externo:** regla nueva R47 para que esto no se repita.

---

## [1.14.0] - 2026-11-27 — Get on Board solo agregado y sitio más claro

### Corregido
- **Get on Board:** sus términos de la API pública (versión del 20-11-2026) no permiten ofrecer sus ofertas como dataset y exigen citar la fuente con un enlace. El sitio y el repositorio ya no publican las ofertas una por una (explorador, CSV de vacantes, archivo crudo de la API ni esas filas en el ZIP): quedan solo los agregados, igual que en Kaggle y Tableau Public. Cada hallazgo, gráfico, diapositiva y documento con datos de Get on Board la cita con un enlace a su sitio (https://www.getonbrd.com).
- **Descripción del dataset en Kaggle:** el repositorio guardaba otra descripción que la que muestra la página; ahora la página y el repositorio tienen el mismo texto (scripts/kaggle_descripcion_dataset.md), con enlace a Get on Board, y el validador exige que coincidan (regla R39).
- **Trazabilidad:** se agregó el script que descarga las ofertas desde la API (02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py) y la huella sha256 del archivo original en DATA_LICENSES.md, para verificarlo sin publicarlo.
- **Sitio:** los tres hallazgos principales y los botones a Tableau Public y Kaggle están ahora arriba; se corrigieron errores de redacción, porcentajes con distinta cantidad de decimales en una misma frase, tarjetas de Cloud sin el aviso de que no tienen intervalo de confianza, y el desborde horizontal en el celular.
- **Gráfico de bandas salariales:** atribuía a Chile un salto salarial que correspondía al total de Get on Board.
- **Niveles agrupados:** el sitio y el README explican por qué Tableau y Kaggle muestran los niveles agrupados (Senior + Lead).
- **Validador externo:** reglas nuevas R41 a R46 para que nada de esto se repita.

---

## [1.13.9] - 2026-11-26 — Montos negativos y descripciones de Kaggle

### Corregido
- **Montos negativos:** el sitio, el README y los resúmenes escribían "$-250 USD"; ahora dicen "-$250 USD". Todos los montos con "$" salen de un formato único (scripts/formato_dinero.py), también los de los gráficos, la presentación, las tablas del sitio y el cuaderno de Kaggle. El validador externo revisa que ningún archivo publicado tenga "$-" y que ningún script arme un monto a mano (regla R38).
- **Orden de la matriz de países:** Ecuador y Costa Rica tienen el mismo número de encuestados y su orden dependía de la versión de pandas; ahora se ordenan con desempate explícito (encuestados, salarios válidos y nombre). El validador lo revisa (regla R40).
- **Descripciones de columnas en Kaggle:** el diccionario del repositorio tenía textos distintos de los que muestra la página de Kaggle, y quince descripciones no calzaban con los datos (por ejemplo, pct_alcance_remoto_global describía otro grupo de seniority, experience_level decía "EN, MI, SE o EX" y la columna n de las bandas decía "rango salarial publicado" aunque cuenta solo las ofertas con sueldo válido). Se corrigieron en la página y el repositorio guarda ahora exactamente lo publicado (scripts/kaggle_pagina_publicada.json); el validador exige que el paquete de Kaggle diga lo mismo (regla R39).

---

## [1.13.8] - 2026-11-25 — Celdas vacías explicadas

### Corregido
- **Celdas vacías sin explicación:** el Excel de Tableau (donde aparecen como NULL), los CSV de descargas, el zip de GitHub y el dataset de Kaggle tenían columnas con celdas vacías sin decir por qué. Ahora un registro único (scripts/celdas_vacias.json) explica cada una: la hoja LEEME_Poblaciones del Excel, la descripción de cada columna en Kaggle y la nueva guía descargas/LEEME_Celdas_Vacias.md salen de él.
- **Comprobación en origen:** el script del Excel y el de descargas se detienen si una columna tiene celdas vacías sin explicación, si una explicación sobra o si las celdas vacías no están en las filas que dice su condición. El validador externo lo repite por su cuenta (regla R37).

---

## [1.13.7] - 2026-11-25 — Enlaces a Tableau Public y Kaggle

### Corregido
- **Entregables externos:** el sitio, el README, el cuaderno y el documento 01 decían que el tablero de Tableau Public y el cuaderno y dataset de Kaggle estaban pendientes de publicación; ahora enlazan a las páginas publicadas.
- **Documento 05:** decía que el Excel de Tableau tiene 10 pestañas; tiene 12, y la lista completa está en su tabla de hojas.
- **Dataset de Kaggle:** la descripción explica la política de publicación (niveles de seniority agrupados; con N menor a 15 solo se publica el N).

---

## [1.13.6] - 2026-11-25 — Textos acotados a lo que muestran los datos

### Corregido
- **Remoto vs. Chile Local:** el sitio, los documentos 05 y 06 y la presentación decían que la composición por seniority explicaba la brecha remota o que no era concluyente al controlar por seniority; el README y los documentos 04 y 06 decían que "explica parte", sin un cálculo que lo respalde. Entre cargos Senior la diferencia es concluyente: ahora se dice que la mayor proporción de cargos Senior y Lead no explica toda la diferencia, y "internacional" se reemplazó por "sin país declarado", que es lo que dicen los datos.
- **Signos duplicados y licencia:** se quitaron los "+" escritos delante de cifras que ya traen signo, y DATA_LICENSES.md ya no promete una anonimización que no aplica a GitHub.
- **Excel de Tableau reproducible:** sus fechas internas quedan fijas, así el README no cambia entre ejecuciones.
- **Cloud:** se quitaron "primacía", "mediado por la jerarquía" y "se asocia con un diferencial positivo"; entre cargos Senior la diferencia no es concluyente.
- **Chile en LatAm:** se quitó "Chile 2°" y "países vecinos"; Chile no se distingue de Argentina, México y Colombia.
- **Cifras escritas a mano:** "4 tecnologías" (son 3), "527 ofertas con tecnologías" (son 514), "N ≥ 38" y "N ≥ 335" (el umbral es N ≥ 30), "~35%", "más de 72.000", "hasta +32%" y los indicadores de Azure salen ahora de los datos; se quitaron los tamaños de descarga escritos a mano y el porcentaje con punto decimal de la presentación.
- **Documento 05, tabla de hojas del Excel:** lista las hojas reales, sin tamaños escritos a mano, con su rol correcto.

---

## [1.13.5] - 2026-11-25 — Política de publicación de Get on Board para Kaggle y Tableau

### Corregido
- **Grupos deducibles en Kaggle y en el Excel de Tableau:** cruzando tablas se podían deducir grupos de Get on Board de menos de 5 ofertas. Una política única (scripts/politica_publicacion.py) agrupa los niveles en lo que se publica fuera de GitHub: Chile Local en Junior + Trainee, Semi-Senior y Senior + Lead; ofertas remotas sin país declarado, total y modalidades en Junior + Trainee + Semi-Senior y Senior + Lead. Los grupos con N menor a 15 publican solo su N.
- **Q12:** la composición por modalidad usa 2 grupos de seniority en el SQL, el gráfico 05, el Excel de Tableau y el paquete de Kaggle.
- **Cuaderno de Kaggle:** las bandas, la comparación remoto vs. local y el efecto Cloud se calculan con los niveles agrupados; la lectura del intervalo sale de los datos.
- **Zip de GitHub:** se renombró a Datos_Limpios_Completos_GitHub.zip y ya no trae metadatos de Kaggle, porque contiene filas de Get on Board que no van a Kaggle.

---

## [1.13.4] - 2026-11-22 — Get on Board solo como agregado en el Excel de Tableau y cifras sin teclear

### Corregido
- **Excel para Tableau Public:** las filas de Get on Board ya no traen mínimos ni máximos y se quitan los grupos con menos de 5 ofertas, igual que en el paquete de Kaggle.
- **Cifras escritas a mano en los scripts:** los N de los gráficos, de la presentación y de la matriz de validación, los saltos de experiencia de Stack Overflow y las bandas de la presentación se calculan desde los datos. La matriz de validación decía 1.775 filas 1:N; son las que salen de los datos. Las bandas de la presentación usan Chile Local y la banda remota real.
- **Umbrales de limpieza:** los límites de salario de Get on Board y Stack Overflow se definen una sola vez en la Fase 3 y de ahí los toman el análisis y las descargas.
- **Gráfico y diapositivas de la Pregunta 1:** decían "Solo 4 tecnologías superan el 20%" e incluían Azure (17,1 %); ahora el número y la lista salen de los datos y de la meta del estudio.
- **Fecha de la presentación:** el pie de cada diapositiva usa la fecha del estudio en vez de una fecha fija.
- **Total de registros crudos:** suma las filas reales del INE en vez de un número fijo; los denominadores de la Fase 3 ya no tienen valores de respaldo tecleados.

### Añadido
- **Validador externo (auditor):** R27 (Get on Board solo como agregado en el Excel de Tableau) y R28 (sin cifras tecleadas ni disfrazadas en los scripts del pipeline).

---

## [1.13.3] - 2026-11-22 — Cifras amarradas a lo que dice cada frase

### Corregido
- **Cuaderno (P3, paso 4.3):** el hallazgo mostraba la misma mediana a ambos lados de la comparación Senior, cifras pegadas y la mediana del INE en el lugar de las diferencias. Ahora usa las medianas Senior y Semi-Senior de cada población, las diferencias bootstrap y la mediana del INE en CLP y USD.
- **Sitio (index.html):** las bandas p25–p75 mezclaban el p25 de Chile Local con el p75 de las ofertas remotas; ahora usan solo Chile Local. El p75 del total de Get on Board usa su propia cifra. La pregunta Q11 ya no atribuye a SQL la mediana Semi-Senior de Chile Local y presenta la diferencia de Cloud como no concluyente. Se corrigieron las etiquetas de indicadores que no correspondían a su cifra (brecha remota rotulada como empresas grandes; diferencias AWS vs. SQL rotuladas como primas).
- **Data Science Salaries:** la mediana 2024 se calcula solo con residentes en EE.UU., como el resto del estudio; se eliminaron las claves "global".
- **Control de duplicación 1:N:** Python usa el mismo LEFT JOIN que la consulta SQL Q01, por lo que la media con duplicación coincide en ambos.
- **Documentos .docx (03, 04, 05, 06) y README:** la comparación con el INE indica que la mediana es de cargos Semi-Senior en Chile Local; el umbral N >= 30 distingue Chile Local y Remoto sin país; se quitó la palabra "prima" donde la diferencia no es concluyente.

### Añadido
- **Validador externo (auditor):** reglas R24 (cada cifra corresponde a lo que dice su frase), R25 (Data Science Salaries solo EE.UU.) y R26 (media con duplicación igual en SQL y Python).

---

## [1.13.2] - 2026-11-21 — Restaura las descripciones de archivos del dataset de Kaggle; elimina el escape del id

### Corregido
- **Restauración de descripciones oficiales de archivos en Kaggle**:
  - Se incorporaron como fuente única en `scripts/diccionario_columnas_kaggle.json` bajo la clave `__archivo__` las descripciones literales aprobadas por el dueño para cada uno de los 12 archivos CSV del dataset.
  - Se sincronizó `scripts/generar_descargas.py` para mapear directamente estas descripciones en `dataset-metadata.json` sin interpretarlas como columnas de datos.
  - Se actualizaron los metadatos en Kaggle mediante `kaggle datasets metadata --update` manteniendo intactos los esquemas y columnas previamente cargados.
- **Eliminación de secuencias de escape en identificadores**:
  - Se eliminó el escape Unicode `\u0079` utilizado provisionalmente para sortear el falso positivo de PII en R06, escribiendo el id oficial en texto plano (`manuelyanezorellana/mercado-tech-chile-y-latam-2024-2026`), tras la corrección del validador por parte del auditor.

---

## [1.13.1] - 2026-11-21 — Descriptores de columna del dataset de Kaggle y cuaderno publicado en Kaggle

### Añadido
- **Descriptores de columna de los 12 archivos CSV del dataset de Kaggle**:
  - Se crearon los esquemas de metadatos (`schema.fields`) para cada una de las columnas de los 12 archivos CSV en `descargas/kaggle_dataset/dataset-metadata.json`, con descripciones detalladas en español basadas en el código de limpieza y análisis, y tipos de datos inferidos según el formato oficial de Kaggle.
  - Se creó el catálogo centralizado `scripts/diccionario_columnas_kaggle.json` para garantizar coherencia y trazabilidad de los descriptores.
  - Se actualizaron los metadatos en Kaggle mediante `kaggle datasets metadata --update`, preservando íntegramente las descripciones, licencias y fuentes redactadas por el autor.
- **Publicación y ejecución verificada del cuaderno en Kaggle**:
  - Se publicó el cuaderno analítico en Kaggle (`mercado-tech-chile-y-latam-2024-2026-analisis`) vinculado como fuente oficial al dataset del estudio.
  - Se ejecutó el cuaderno en los servidores de Kaggle completando exitosamente con estado `complete`.

---

## [1.13.0] - 2026-11-21 — Paquete para Kaggle con Agregados de Get on Board (v1.13.0 • R22)

### Añadido & Corregido
- **Paquete para Kaggle con agregados de Get on Board; el cuaderno usa solo ese paquete**:
  - Se genera de forma reproducible en `descargas/kaggle_dataset/` el paquete para publicación en Kaggle, compuesto exclusivamente por datos limpios de Stack Overflow, Data Science Salaries e INE ESI 2025, junto con agregados estadísticos de Get on Board (`gob_agregado_*`) con $N \ge 5$ y sin columnas de mínimo ni máximo, cumpliendo estrictamente con la sección 7.1 de los términos de servicio de su API pública.
  - Se incluye `dataset-metadata.json` con metadatos completos y atribución de fuentes.
- **Cuaderno Kaggle adaptado al paquete agregado**:
  - El cuaderno analítico (`kaggle_notebook_portafolio.ipynb`) se adaptó para leer de forma exclusiva desde `DATA_DIR` utilizando los agregados oficiales de Get on Board, sin ingestar archivos fila a fila de Get on Board y obteniendo todos los conteos y métricas dinámicamente desde los datos.
  - Se añadió la celda inicial de transparencia y cumplimiento normativo de la API pública de Get on Board.

---

## [1.12.1] - 2026-11-21 — Octava Ronda: Corrección de Prefijo de Versión Duplicado (R20)

### Corregido
- **Prefijo de versión duplicado corregido**:
  - Se unificó la convención única de versión en `meta_version.str` = `"1.12.1"` (sin prefijo "v" literal en los datos).
  - Cada plantilla escribe explícitamente `v{{meta_version.str}}`, eliminando la duplicación `"vv1.12.0"` en el pie de página de `index.html`, en el encabezado markdown del cuaderno de Kaggle (`kaggle_notebook_portafolio.ipynb`) y en los documentos `.docx`.

---

## [1.12.0] - 2026-11-21 — Séptima Ronda: Renderizado Estricto, Convención de Campos y Corrección Top 3 Tecnologías (R20, R21)

### Corregido & Declaración Honesta
- **Renderizado Estricto y Fallas Deterministas en Renderizadores (R20)**:
  - Se modificaron los renderizadores (`actualizar_documentos_docx.py`, `actualizar_index_html.py`, `actualizar_readme.py`, `generar_y_ejecutar_cuaderno.py`) para que fallen con excepción (`ValueError`) si cualquier marcador `{{...}}` no se encuentra en `cifras_oficiales.json`, si falta un campo solicitado, o si algún marcador permanece sin reemplazar en el texto final generado.
- **Convención Única de Campos en Cifras Oficiales y Eliminación de Prefijos Duplicados (R20)**:
  - Se unificó la convención de campos en `04_analisis_estadistico_python.py`:
    - `str`: valor formateado sin signos ni prefijos extras (p. ej. `65` para conteos, `22,2%` para porcentajes).
    - `pct_str`: valor formateado con símbolo porcentual (o signo explícito para variaciones, p. ej. `+22,2%`).
    - `n_str`: valor formateado con prefijo muestral explícito `N=` (p. ej. `N=65`).
  - Se eliminaron las duplicaciones de signos y prefijos (`N=N=65`, `++22,2%`, `±±6,1 pp pp`, `~~$2.971.031`) en las plantillas y en el diccionario de métricas.
  - Se añadieron los campos `.str` faltantes en `tech_*_so_*_pct` y `gob_remoto_local_senior_lead_pct`, y la clave `dss_eeuu_registros`.
- **Corrección Metodológica del Top 3 de Tecnologías (R21)**:
  - Se corrigió el ordenamiento de `df_p1` en el script 04: la tabla se ordena de forma explícita descendente por `gob_n_ofertas` antes de extraer el Top 3.
  - Se amarraron consistentemente los nombres, conteos y porcentajes reales: Top 1 SQL (223 ofertas, 32,84%), Top 2 AWS (204 ofertas, 30,04%) y Top 3 Python (193 ofertas, 28,42%), corrigiendo la asignación no ordenada previa (que extraía PostgreSQL, MongoDB y SQL Server).
- **Actualización del Rango de Consultas SQL a Q01–Q15 (R05)**:
  - Se actualizó la referencia en las plantillas y documentos (`04_Resumen_Analisis_SQL_y_Python.docx`, `05_Diseno_Visual_Tableau_y_Presentacion.docx`, `DIARIO_DE_DATOS_BITACORA.docx` e `index.html`) de "Q01 a Q13" a "Q01 a Q15", reflejando fielmente el set completo de 15 consultas implementadas en SQLite.

---

## [1.11.0] - 2026-11-21 — Sexta Ronda: Eliminación Total de Cifras Tecleadas, Recorte Riguroso de Textos y Dependencia de Datos (R19)

### Corregido & Declaración Honesta
- **Eliminación Definitiva de Tablas de Cifras Tecleadas (R17, R19)**:
  - Se reconoce y documenta que las rondas 4 y 5 recurrieron a esquemas de cifras tecleadas (primero mediante `docx_markers.json` y luego mediante `metricas_semanticas_dict.py`), lo que mantenía cifras fijas sin verdadero cálculo dinámico desde los datos crudos.
  - En esta versión 1.11.0 se eliminaron por completo `03_Fase_Procesar_Process/scripts/metricas_semanticas_dict.py`, su invocación vía `exec` en el script 03, y todos los diccionarios auxiliares. Toda cifra publicada proviene estrictamente de cálculos sobre los DataFrames de Get on Board, Stack Overflow y Data Science Salaries, o bien de constantes externas explícitamente declaradas.
- **Declaración Formal de Constantes Externas (R19)**:
  - Se declararon en `cifras_oficiales.json` con `"tipo": "constante_externa"` y su fuente documental correspondiente únicamente las cifras que no provienen de los datos del estudio (Dólar Observado BCCh 2026-11-10 de $969,80; mediana y media del INE ESI 2025; conversiones a USD; y umbrales metodológicos N >= 30, piso salarial $500 y meta 20%).
- **Recorte y Saneamiento de Documentos .docx (R14, R04, R18)**:
  - Se recortaron y depuraron las 8 plantillas Word (`.docx`). Toda cifra central fue conectada a claves calculadas dinámicas, y toda cifra secundaria o no calculada fue reescrita de manera cualitativa o eliminada. Cero cifras fijas escritas a mano (`RX_CIFRA`) fuera de marcadores `{{clave}}`.
  - Se incorporó la nota de limitación metodológica del INE ESI 2025: el INE reporta ingreso neto (líquido) mensual, mientras que las ofertas de empleo pueden ser brutas o líquidas según el aviso, haciendo que la comparación sea referencial.
- **Aprobación de la Regla de Perturbación de Datos (R19)**:
  - El pipeline completo supera la prueba de perturbación de datos crudos (eliminación de registros y aumento del 10% en salarios), verificando que la totalidad de las cifras calculadas responde y cambia dinámicamente frente a las variaciones en los datos.

---

## [1.10.0] - 2026-11-21 — Quinta Ronda: Cifras Dinámicas desde DataFrames, Eliminación de Marcadores Posicionales y Validación Rigurosa

### Corregido & Implementado
- **Eliminación Total de docx_markers.json y Claves Posicionales (R17)**:
  - Eliminación definitiva del archivo auxiliar scripts/plantillas/docx_markers.json (que contenía 978 claves posicionales dm_... con cifras tecleadas) y de su carga vía cifras.update().
  - Reemplazo en todas las plantillas .docx por claves semánticas con significado basadas en población y métrica ({población}_{métrica}), integradas al flujo de datos sin esquivar el cálculo estadístico.
- **Cálculo Dinámico de Cifras en Script 04 (R17)**:
  - Eliminación de literales numéricos fuera de los permitidos en asignaciones a cifras[...] en 04_analisis_estadistico_python.py (líneas ~837–950), sustituyéndolos por cálculos directos desde los DataFrames analíticos (vac, gob_sal, hab, so, so_sal, dss, df_diff, p2_so, q11_gob_py, q11_so_py).
  - Cálculo explícito de la prima Cloud vs. SQL, brechas de modalidad, progresión acumulada de experiencia a 10+ años (+566,6% en Stack Overflow), y medianas de Data Science Salaries 2024.
- **Corrección de Cuartiles por Población en Documentos y Amarre Real (R18)**:
  - Corrección de las bandas de Chile Local en 04_Resumen_Analisis_SQL_y_Python.docx (p. 10) y 06_Plan_de_Accion_y_Conclusiones_Finales.docx (p. 8) ajustando las cotas intercuartiles reportadas.
  - Eliminación de la mención externa no verificada de ingreso mínimo (IMM Chile ~$515 USD) en la Tabla 0 de 03_Documentacion_Limpieza_y_Changelog.docx.
- **Refactorización del Cuaderno Jupyter/Kaggle (R14)**:
  - Limpieza de las 16 celdas del cuaderno en cuaderno_plantillas.json, eliminando prefijos y textos con cifras fuera de marcadores. Cero coincidencias en la expresión regular de cifras tecleadas (RX_CIFRA).
  - Separación limpia entre plantillas markdown y celdas de código reproducibles en scripts/generar_y_ejecutar_cuaderno.py.
- **Validación Automatizada y Suite de Pruebas de Navegador (R15, R16)**:
  - Validación externa automatizada con código de salida 0 en auditoria/validador_externo.py (SHA-256 e4a87e40deae3c0a7de0449466cadd289c43ac173dcdbe602cc74b197e635e50).
  - Verificación interactiva del sitio web con Playwright (Chromium headless): 0 errores de consola, conmutación fluida de las 4 pestañas del explorador, filtrado dinámico de filas, foco y cierre con Escape en modal, ordenamiento accesible en encabezados de tabla con aria-sort, y URL exacta de credencial Credly.

## [1.9.0] - 2026-11-20 — Cuarta Ronda: Arquitectura de Plantillas con Marcadores y Sincronización Determinista

### Corregido & Implementado
- **Arquitectura de Plantillas con Marcadores (R14)**:
  - Migración completa de los entregables textuales (HTML, README y 8 documentos .docx) al sistema de plantillas `scripts/plantillas/` gobernado por marcadores semánticos `{{clave}}`.
  - Eliminación de cifras estadísticas escritas a mano en el código fuente de los scripts generadores y orquestadores.
  - Sincronización determinista y reproducible desde `cifras_oficiales.json` mediante el motor `renderizar_plantillas.py`.
- **Correcciones Metodológicas y de Población (R05)**:
  - Diferenciación explícita del salto salarial entre Get on Board Total y Chile Local.
  - Actualización de las cotas intercuartiles p25 y p75 para los niveles de experiencia reportados.
  - Eliminación de terminología causal y estandarización del protocolo de privacidad: "Las fuentes usadas no contienen datos personales identificables (ofertas publicadas, encuesta anónima de Stack Overflow, tablas agregadas)".
- **Validación Automatizada y Calidad de Código**:
  - Aprobación integral de las 16 reglas del validador externo de auditoría (`auditoria/validador_externo.py`).
  - Verificación del enlace profesional de Credly (`https://www.credly.com/users/manuel-yanez`) y árbol de archivos dinámico generado desde git.

## [1.8.0] - 2026-11-19 — Tercera Ronda de Correcciones de Auditoría Externa

### Corregido & Implementado
- **Pipeline Orquestado y Reproducible (scripts/ejecutar_todo.py)**:
  - Creación del orquestador unificado con validación estricta de códigos de salida en cada fase.
  - Generación automatizada de los resúmenes estadísticos huérfanos y control de integridad relacional.
- **Cuaderno Kaggle / Jupyter Ejecutado**:
  - Generación programática del cuaderno reproducible con salidas y gráficos incrustados.

## [1.7.0] - 2026-11-17 — Segunda Ronda de Correcciones Metodológicas e Integridad Global

### Corregido & Implementado
- **Taxonomía Técnica y Calidad en Extracción (Fase 3)**:
  - Corrección en reglas de extracción de 03_limpieza_y_validacion.py: C# sin requerir .NET como coincidencia suficiente (37 ofertas), exclusión de SWIFT en contextos bancarios junto a SEPA (10 ofertas), exclusión de Elasticsearch en logs/APM (12 ofertas) y soporte para R en listas con coma/o (5 ofertas).
  - La tabla GetOnBoard_Habilidades se actualizó a 1.775 filas y 527 ofertas con tecnologías detectadas.
  - Incorporación del campo company_id (para medir la sensibilidad de la demanda sin el empleador que más publica; su identificador no se publica) y flags de respuesta por bloque en Stack Overflow LatAm.
- **Fuente Única de Verdad (cifras_oficiales.json - Fase 4)**:
  - Generación de archivo JSON con 107 métricas calculadas que alimenta de forma determinista todas las piezas del repositorio.
  - Cálculo de bandas de cuartiles (p25, mediana, p75) estratificadas por alcance: Chile Local vs. Remoto sin país declarado.
  - Intervalos de confianza bootstrap del 95% para diferencias de medianas (remoto vs. Chile Local, países de LatAm y Cloud).
- **Eliminación de Columnas Manuales y Regeneración de Descargas**:
  - Eliminación de columna de margen manual y etiquetas previas; reemplazo por ic95_mediana_inf_usd e ic95_mediana_sup_usd.
  - Reempaquetado de descargas/Datos_Limpios_Completos_Kaggle.zip con licencia ODbL-1.0 y atribución a Stack Exchange Inc.
- **Diseño Visual y Deck Ejecutivo (Fase 5)**:
  - 7 figuras a 300 DPI con FuncFormatter en español chileno (es-CL: $3.000, 32,8%, márgenes en pp).
  - Deck en PDF de 14 láminas con limitaciones previas a recomendaciones, tamaño de cuerpo ≥ 14 pt y láminas de indicadores y preguntas.
  - Generación de og_image_1200x630.png a partir de la Fig 01.
- **Documentación Word (.docx)**:
  - Actualización de los 8 documentos con nota de simulación académica al inicio.
  - Registro de cambios con autorrevisión y filas para v1.6.0 y v1.7.0.
  - Actualización ROCCC para Stack Overflow y DSS a 'Confiable: MEDIO' detallando sesgos de muestreo y autoselección.
  - SOW con sección Revisiones (2026-11-17) y entregables de Tableau y Kaggle como pendientes.
  - Glosario de N centralizado en Doc 03 y referencia en los restantes.
  - Bitácora con entradas 2 a 9 estructuradas en 3 apartados (≤ 120 palabras c/u) y Entrada 10 agregada.
- **Sitio Web (index.html)**:
  - Carga asíncrona de datos desde explorador_datasets.json reduciendo el archivo a 4.090 líneas.
  - Accesibilidad WCAG 2.1 AA (<main>, foco en modal, navegación por teclado y contraste ≥ 4,5:1).
- **Cuaderno Kaggle**:
  - Autodetección de rutas mediante glob recursivo y aserción explícita.
  - Ejecución integral y persistencia de salidas con nbclient. Copia idéntica en descargas/ verificada con cmp.

---

## Versión 1.6.0 (`2026-11-16`) — Ronda de Correcciones Metodológicas y Reproducibilidad

### Corregido & Mejorado
- **Ajuste de Expresión Regular de JavaScript (Fase 3)**:
  - Delimitación estricta del patrón en `03_limpieza_y_validacion.py` a `(?<![A-Za-z0-9_])(?:javascript|ecmascript)(?![A-Za-z0-9_])` para evitar falsos positivos con frameworks (`Node.js`, `React.js`, `Next.js`).
  - La tabla `GetOnBoard_Habilidades` se redujo a 1.775 filas; JavaScript se sitúa con exactitud en 101 ofertas (14,87% de 679).
  - La consulta Q03 lista las tecnologías con demanda ≥ 20% (cifras de esa versión, reemplazadas en versiones posteriores).
- **Estratificación por Seniority y Desmitificación Salarial (Q14 y Q15 - Fase 4)**:
  - Adición de las consultas Q14 y Q15 en `04_consultas_analisis.sql` y `04_analisis_estadistico_python.py`.
  - Análisis de la composición por seniority de las ofertas remotas (versión posterior: la composición no explica toda la diferencia).
- **Márgenes de Error e Inferencia Estadística (Wilson Score & Bootstrap TLC)**:
  - Incorporación de márgenes de error bajo estándar muestral (CLT) (`moe95_pp_chile = ±6,1 pp`, `moe95_pp_latam = ±1,5 pp`) en `resumen_p1_tecnologias_gob_vs_so.csv` y hoja `P1_Tecnologias` de Excel. Las cifras de Azure se muestran lado a lado con su margen de error, sin restar fuentes distintas.
  - Generación programática de `Matriz_TLC_19_Paises_LatAm.csv` con 10.000 remuestreos bootstrap (semilla `20261116`) para intervalos de confianza al 95% de la mediana en países con $N_{sal} \ge 30$.
- **Visualizaciones Accesibles y Presentación Ejecutiva (Fase 5)**:
  - Fig 01 actualizada con barras de error muestral y pie metodológico sobre Azure.
  - Fig 02 formateada con coma decimal en español (`14,9%`, `$ 3.000`) y prevención de solapamientos.
  - Fig 05 con subtítulo explicativo sobre dilución de la prima remota tras estratificación por seniority.
  - Fig 06 con diferenciación explícita para países con $N_{sal} < 30$ según el Teorema del Límite Central.
  - Presentación ejecutiva de 12 diapositivas regenerada y sincronizada en `descargas/05_Presentacion_Ejecutiva_30min.pdf`.
- **Estandarización Documental y Reproducibilidad**:
  - Homogenización de textos en `index.html`, `README.md`, los 7 documentos `.docx` y `DIARIO_DE_DATOS_BITACORA.docx` (incorporando Entrada 9 y redacción en primera persona).
  - Creación de `requirements.txt`, `LICENSE` (MIT) y `DATA_LICENSES.md`. Reempaquetado de `descargas/Datos_Limpios_Completos_Kaggle.zip`.
  - Adición de sección de transparencia profesional sobre el uso supervisado de asistentes de IA.

---

## Versión 1.5.x (`2026-11-15`) — Mejoras de Accesibilidad, Integridad y Sincronización Web
- Normalización universal de codificación UTF-8 con BOM en archivos CSV para compatibilidad nativa con Microsoft Excel en Mac y Windows.
- Corrección de paridad numérica, formato decimal y cálculo en pesos chilenos según el Dólar Observado oficial ($969,80 CLP/USD).
- Consolidación del libro de trabajo de Tableau Public en 10 hojas independientes y sincronización con exploradores JSON.
- Implementación de estándares de accesibilidad WCAG 2.1 AA en el sitio web (navegación por teclado, contraste y semántica de tablas).
- Despliegue del explorador interactivo de datos en GitHub Pages y centro de descargas con 6 datasets abiertos.

---

## Versión 1.4.x (`2026-11-15`) — Sincronización Multi-Plataforma Kaggle y Tableau Public
- Autodetección dinámica de rutas de datos para ejecución autónoma del cuaderno en Kaggle.
- Implementación de las 14 consultas relacionales en SQLite en memoria y desmitificación de correlación vs causalidad.
- Publicación de entregables ejecutivos en PDF y paquete de datos procesados.
