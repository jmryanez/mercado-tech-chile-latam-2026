"""Política única de publicación de Get on Board (única fuente de la regla).

Aplica a TODO lo público: archivos en git, sitio web, README, descargas, explorador,
Excel de Tableau Public, archivo ZIP, documentos .docx, PDF ejecutivo, gráficos, cuaderno
y paquete de datos de Kaggle.

Reglas:
1. Niveles de seniority permitidos:
   - Total Get on Board y modalidades: «Junior + Trainee + Semi-Senior» y «Senior + Lead».
   - Chile Local (y modalidades Híbrido y Presencial): «Junior + Trainee», «Semi-Senior» y «Senior + Lead».
   - Remotas sin país declarado: «Junior + Trainee + Semi-Senior» y «Senior + Lead».
   - Tecnología × seniority: solo «Senior + Lead».
   - Categoría × seniority: no se publica.
   Nunca Trainee, Junior, Senior o Lead sueltos.
2. Grupos con N < 15: solo se publica el N, sin ninguna otra cifra. Ningún grupo de 1 a 4 ofertas.
3. Sin mínimos ni máximos de Get on Board.
4. Las tablas de bandas no llevan promedios de grupos.
5. Cada tabla pública lleva la columna `fuente_url` con el enlace de todas las fuentes de cada fila
   (registro único FUENTES; se escribe solo con escribir_csv_publico / sellar_fuentes).
6. Tablas detalladas y cifras internas residen únicamente en 04_Fase_Analizar_Analyze/resumenes_internos/.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

SENIOR_LEAD = "Senior + Lead"
JUNIOR_TRAINEE = "Junior + Trainee"
SEMI_SENIOR = "Semi-Senior"
RESTO = "Junior + Trainee + Semi-Senior"
CHILE_LOCAL = "Chile Local"
N_MIN_ESTADISTICOS = 15
PREFIJOS_ESTADISTICOS = ("media", "mediana", "p25", "p75", "min", "max", "amplitud", "ic95")

# Registro único de fuentes (ronda 21): nombre y enlace de cada fuente. Todas las piezas (tablas, gráficos, diapositivas,
# sitio, cuaderno y documentos) toman de aquí el enlace, y cada bloque que use datos de una fuente lleva su enlace.
# Data Science Salaries (ronda 22): el archivo crudo del estudio es exactamente el dataset de Kaggle «Data Science Salaries
# 2024» de Sazidul Islam (mismas 11 columnas, mismas 6.599 filas por año), que compila datos de ai-jobs.net y se
# publica con licencia ODbL 1.0 (la base) / DbCL 1.0 (los contenidos). La fuente directa es esa, no el repositorio CC0
# de foorilla (otro archivo, con otras columnas y datos de 2025). CREDITO_FUENTE guarda autor, origen y licencia, y
# todas las piezas lo toman de aquí.
FUENTES = [
    # clave, nombre visible, enlace, patrón en el texto, fichas en nombres de columnas o archivos
    ("gob", "Get on Board", "https://www.getonbrd.com", r"get on board|\bgob\b|getonbrd", ("gob", "getonboard")),
    ("so", "Stack Overflow Developer Survey 2024", "https://survey.stackoverflow.co/2024/", r"stack overflow|\bso\b", ("so", "stackoverflow")),
    ("dss", "Data Science Salaries 2024 (Kaggle)", "https://www.kaggle.com/datasets/sazidthe1/data-science-salaries", r"data science salaries|\bdss\b", ("dss", "datasciencesalaries")),
    ("ine", "INE, ESI 2025", "https://www.ine.gob.cl/", r"\bine\b|\besi\b", ("ine",)),
    ("bcch", "Banco Central de Chile, Dólar Observado", "https://www.bcentral.cl/", None, ("bcch", "clp")),
]
# Ronda 25 (bloqueante B1 de la cuarta auditoría de cierre): el Banco Central aporta solo el tipo de cambio, así que un
# texto lo usa cuando CONVIERTE moneda, no cuando solo nombra la unidad CLP o un monto propio en CLP (la mediana del INE):
# un monto «~X CLP», «CLP/USD» o «USD/CLP», «Ref. CLP» / «CLP (Ref.», «tipo de cambio», un monto en CLP junto a un monto
# en USD en la misma frase y el valor del dólar observado leído de cifras_oficiales.json (sin teclearlo; ver
# patron_bcch). El validador externo (R81_FUENTES y R114) usa el mismo patrón.
# Revisión de los cambios (ronda 25): «tipo de cambio» cuenta solo si lo sigue un valor o su referencia (la agenda
# que nombra el tema «tipo de cambio» no convierte nada); se agregan los montos en pesos escritos en palabras («unos
# 1.959.000 pesos», «convertido a pesos») y la conversión «$680.000 / $701,18» (un monto de 100.000 o más junto a uno
# menor que 1.000.000, unidos por «/» o «=»).
RX_BCCH = (r"bcch|d[óo]lar observado|banco central|tipo de cambio\b[^.\n]{0,40}?(?:\d|referencia|oficial|observado)"
           r"|\bclp\s?/\s?usd\b|\busd\s?/\s?clp\b|\bref\.?\s?clp\b|\bclp\s?\(?ref\b|~\s?\$?\d[\d.,]*\s?clp\b"
           r"|\d[\d.,]*\s?clp\b[^\n!?•|]{0,40}?\d[\d.,]*\s?usd\b|\d[\d.,]*\s?usd\b[^\n!?•|]{0,40}?\d[\d.,]*\s?clp\b"
           r"|(?:~|\bunos|\bunas|\baprox\.?|\baproximadamente|\bequivalentes? a|\bcerca de)\s*\$?\d[\d.,]*\s*(?:de\s+)?pesos\b"
           r"|convertid[oa]s? a (?:pesos|d[óo]lares)"
           r"|\$\s?(?:\d{3}(?:\.\d{3})+|\d{1,3}(?:\.\d{3}){2,})(?:,\d+)?\s*[/=]\s*\$\s?\d{1,3}(?:\.\d{3})?(?:,\d+)?(?![\d.])")
_CIFRAS_PUBLICAS = Path(__file__).resolve().parent.parent / "04_Fase_Analizar_Analyze" / "resumenes" / "cifras_oficiales.json"


def patron_bcch() -> str:
    """Patrón del BCCh más el valor publicado del dólar observado (p. ej. «969,80»), leído de cifras_oficiales.json.
    Antes de la fase 4 (las cifras aún no existen) ningún texto trae ese valor, así que el patrón base basta."""
    rx = RX_BCCH
    try:
        import json as _json
        s = str(_json.loads(_CIFRAS_PUBLICAS.read_text(encoding="utf-8"))["dolar_observado_bcch"]["str"])
        rx += "|" + re.escape(s.lstrip("$").strip().lower())
    except (OSError, KeyError, ValueError):
        pass
    return rx


def _patron(clave: str, rx):
    return patron_bcch() if clave == "bcch" else rx
URL_FUENTE = {c: u for c, _, u, _, _ in FUENTES}
NOMBRE_FUENTE = {c: n for c, n, _, _, _ in FUENTES}
# Crédito y licencia de cada fuente, tal como se escriben junto al enlace en todas las piezas
CREDITO_FUENTE = {
    "gob": "API pública, corte 2026-11-10",
    "so": "ODbL 1.0 / DbCL 1.0",
    "dss": "Sazidul Islam, con datos de ai-jobs.net; ODbL 1.0 / DbCL 1.0",
    # Ronda 24: toda fuente lleva crédito no vacío, para que ninguna cita termine en la URL desnuda
    "ine": "Instituto Nacional de Estadísticas de Chile",
    "bcch": "serie oficial al 2026-11-10",
}
LICENCIA_FUENTE = {"so": "ODbL 1.0 / DbCL 1.0", "dss": "ODbL 1.0 / DbCL 1.0"}


def cita_texto(clave: str, nombre: str = None, credito: str = None) -> str:
    """Cita de una fuente en texto plano (regla R108, ronda 24). Forma única: «Nombre: URL (crédito)».
    La URL va siempre seguida de un espacio ASCII: Kaggle (Provenance), los visores de PDF y los lectores de
    texto convierten la URL en enlace y meten en él la puntuación pegada («)», «;», «»»...). En la ronda 23 la
    forma «Nombre (URL)» dejó los enlaces de la procedencia de Kaggle en 404 por el «)». El crédito nunca es vacío."""
    n = nombre or NOMBRE_FUENTE[clave]
    cred = CREDITO_FUENTE[clave] if credito is None else credito
    if not cred:
        raise ValueError(f"R108: la cita de {clave} necesita crédito, si no termina en la URL desnuda")
    return f"{n}: {URL_FUENTE[clave]} ({cred})"


def renglon_texto(claves, prefijo: str = "Fuentes: ", nombres: dict = None, creditos: dict = None, cierre: str = ".") -> str:
    """Renglón de fuentes en texto plano (R108): único productor para docx, diapositivas, pies de gráficos,
    manifiesto, procedencia de Kaggle y LEEME. Citas en el orden del registro, separadas por « • »."""
    nombres, creditos = nombres or {}, creditos or {}
    partes = [cita_texto(c, nombre=nombres.get(c), credito=creditos.get(c)) for c, *_ in FUENTES if c in claves]
    return (prefijo + " • ".join(partes) + cierre) if partes else ""


# R108 (ronda 24): una URL en texto plano es «https?://» más todo lo que no sea espacio ASCII ni salto de línea
# (así la ve un enlazador). Debe terminar en un carácter que no sea puntuación de cierre y seguirla un espacio
# ASCII, un salto de línea o el fin del texto.
URL_TEXTO_RX = re.compile(r"https?://[^ \n\r\t]+", re.I)
FIN_URL_PROHIBIDO = ")]}>.,;:!?'\"»”’…"


# Caracteres que puede llevar una URL (RFC 3986); el último debe ser letra, número o «/».
_URL_CARACTERES = re.compile(r"^[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]+$")


def urls_inseguras(texto: str) -> list:
    """URL de un texto plano que un enlazador cortaría mal (R108). Vacía si todas son seguras: cada URL termina en
    letra, número o «/» y no trae nada fuera de los caracteres de una URL (espacio duro, raya, «»», «|»...)."""
    malas = []
    for m in URL_TEXTO_RX.finditer(texto or ""):
        u = m.group(0)
        if u[-1] in FIN_URL_PROHIBIDO or not re.search(r"[A-Za-z0-9/]$", u) or not _URL_CARACTERES.match(u):
            malas.append(u)
    return malas


def exigir_urls_seguras(texto: str, donde: str) -> str:
    """Corta la generación si un texto plano trae una URL con puntuación pegada (R108)."""
    malas = urls_inseguras(texto)
    if malas:
        raise ValueError(f"R108 {donde}: URL con puntuación o espacio duro pegados: {malas[:3]}")
    return texto


URL_GOB = URL_FUENTE["gob"]
URL_SO = URL_FUENTE["so"]
URL_DSS = URL_FUENTE["dss"]
URL_INE = URL_FUENTE["ine"]
URL_BCCH = URL_FUENTE["bcch"]
SEP_URLS = " ; "
# Ronda 25 (mejora 10): página de los términos de uso de Get on Board, cuya sección 7.1 resume USO_FUENTE["gob"]
URL_TOS_GOB = "https://www.getonbrd.com/about/tos"


# Ronda 24 (licencias en las descargas): qué permite cada fuente, en texto plano y sin datos internos (ni nombre
# del archivo crudo de Get on Board, ni huella, ni conteos). Lo usan LEEME_Licencias.txt (descargas/ y el ZIP) y el
# Excel de Tableau.
USO_FUENTE = {
    "gob": "Términos de uso de Get on Board, sección 7.1 (uso de la API pública): " + URL_TOS_GOB + " (consultados el "
           "2026-12-08). Este proyecto cumple tres de sus condiciones así: (a) cita a Get on Board como fuente, con un enlace "
           "a " + "https://www.getonbrd.com" + " junto a cada estadística que muestra; (e) no vende, no licencia ni entrega a "
           "terceros los Datos Públicos de la API (las ofertas, los perfiles de empresas y las estadísticas que devuelve la "
           "API) como dataset, exportación masiva o feed; (i) usa el nombre Get on Board solo para esa atribución y no "
           "sugiere respaldo ni alianza con Get on Board. Los archivos gob_agregado_* del dataset de Kaggle y las demás "
           "tablas de Get on Board de este proyecto son agregados calculados por el autor (medianas, cuartiles y conteos de "
           "grupos con N ≥ 5; los grupos con N < 15 publican solo su N), no ofertas ni Datos Públicos de la API; esa es la "
           "lectura del autor de los términos, no una autorización de Get on Board. La condición (d) pide refrescar al "
           "menos cada 24 horas los Datos Públicos que se muestran; según esa misma lectura del autor, no se aplica a este "
           "estudio, que publica agregados propios de un corte fijo (2026-11-10) y no anuncios, así que esas cifras no se "
           "actualizan. Las ofertas individuales no se publican.",
    "so": "Base de datos bajo Open Database License (ODbL) 1.0 y contenidos bajo Database Contents License (DbCL) 1.0. "
          "Atribución: Stack Exchange Inc., Annual Developer Survey 2024. Los derivados se comparten con ODbL 1.0.",
    "dss": "Base de datos bajo Open Database License (ODbL) 1.0 y contenidos bajo Database Contents License (DbCL) 1.0. "
           "Atribución: Data Science Salaries 2024, Sazidul Islam (Kaggle), con datos de ai-jobs.net. Los derivados se "
           "comparten con ODbL 1.0.",
    "ine": "Estadísticas oficiales del Estado de Chile: se usan solo los tabulados publicados, citando a la fuente "
           "institucional (Instituto Nacional de Estadísticas, ESI 2025).",
    "bcch": "Serie oficial de acceso público: se usa el Dólar Observado al 2026-11-10 citando al Banco Central de Chile.",
}


def texto_licencias(version: str) -> str:
    """LEEME_Licencias.txt: una sección por fuente del registro, con su cita (R108) y lo que permite su licencia."""
    out = ["LICENCIAS DE LOS DATOS - Mercado Tech Chile y LatAm 2024-2026 (versión " + version + ")", "",
           "Cada archivo CSV trae en su columna fuente_url el enlace de las fuentes de sus filas.", ""]
    for i, (c, *_r) in enumerate(FUENTES, 1):
        out += [f"{i}. {cita_texto(c)}", f"   {USO_FUENTE[c]}", ""]
    out += [NOTA_LICENCIA_CODIGO, ""]
    return exigir_urls_seguras("\n".join(out), "LEEME_Licencias.txt")


# Ronda 25 (mejora 4): el código del repositorio es MIT, pero Kaggle publica la copia del cuaderno con la licencia que
# asigna a los cuadernos públicos (Apache 2.0). Lo dicen con el mismo texto el LEEME, DATA_LICENSES.md y el cuaderno.
NOTA_LICENCIA_CODIGO = ("La licencia MIT (archivo LICENSE) cubre solo el código del repositorio. La copia del cuaderno publicada en "
                        "Kaggle queda bajo la licencia que Kaggle asigna a los cuadernos públicos (Apache 2.0). Ninguna de "
                        "las dos licencias cubre los datos: cada conjunto de datos sigue los términos de su fuente.")


def texto_data_licenses(version: str, gob: dict) -> str:
    """DATA_LICENSES.md (ronda 25, corrección 5 de la revisión del plan): se genera desde el registro único (FUENTES,
    CREDITO_FUENTE y USO_FUENTE), igual que LEEME_Licencias.txt, así que nombra las mismas fuentes, con su URL, crédito y
    licencia. `gob` trae lo que solo sabe el pipeline: nombre y huella sha256 del archivo original de Get on Board, su
    número de ofertas, las categorías descargadas y las filas del crudo de Data Science Salaries."""
    out = ["# Licencias de los Datos (Data Licenses)", "",
           f"Versión del estudio: {version}. Este archivo se genera desde el registro único de fuentes "
           "(scripts/politica_publicacion.py), el mismo que produce descargas/LEEME_Licencias.txt. El proyecto usa "
           f"{len(FUENTES)} fuentes, cada una con sus propios términos de uso:", ""]
    extra = {
        "gob": [f"El archivo original de la descarga (`{gob['archivo']}`, {gob['ofertas']} ofertas) se conserva fuera del "
                f"repositorio. Su huella sha256 es `{gob['sha256']}`: quien reciba ese archivo puede comprobar que es "
                "exactamente el que usó el análisis.",
                f"Cómo se descargó: `02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py` ({gob['categorias']} "
                "categorías tech, en inglés). Al ejecutarlo hoy trae las ofertas vigentes de ese día, no las del corte del estudio."],
        "dss": [f"Archivo crudo del estudio: `data_science_salaries.csv` del dataset de Kaggle ({gob['dss_filas']} registros)."],
        "ine": ["El Secreto Estadístico (Ley N° 17.374) protege los datos individuales de las personas encuestadas; aquí "
                "solo se usan los tabulados publicados."],
        "bcch": ["Solo aporta el tipo de cambio: cada pieza que convierte montos entre CLP y USD lo cita en el mismo bloque."],
    }
    for i, (c, n, u, _rx, _f) in enumerate(FUENTES, 1):
        out += [f"{i}. **{n}**: [{u}]({u}) ({CREDITO_FUENTE[c]})", f"   - {USO_FUENTE[c]}"]
        out += [f"   - {x}" for x in extra.get(c, [])] + [""]
    out += ["---", f"*Nota de licenciamiento*: {NOTA_LICENCIA_CODIGO}", ""]
    return "\n".join(out)


def renglon_fuentes(claves, formato: str = "md") -> str:
    """Renglón «Fuentes: …» con nombre, enlace y crédito de cada fuente, en el orden del registro (regla R81).
    Solo Markdown (README, LEEME .md); el texto plano lo arma renglon_texto() (R108)."""
    if formato != "md":
        raise ValueError("renglon_fuentes solo escribe Markdown; para texto plano use renglon_texto()")
    partes = []
    for c, n, u, _, _ in FUENTES:
        if c not in claves:
            continue
        cred = CREDITO_FUENTE.get(c, "")
        partes.append(f"[{n}]({u})" + (f" ({cred})" if cred else ""))
    return ("Fuentes: " + " • ".join(partes) + ".") if partes else ""


def fuentes_por_seccion_md(md: str, sin=(), graficos: dict = None) -> str:
    """Regla R81/R102 (ronda 22): cada sección de un Markdown público (README, LEEME) que nombra una fuente termina con su renglón «Fuentes:» con
    enlace (como los bloques del sitio y las celdas del cuaderno). El texto de los bloques de código no cuenta.
    Ronda 25 (mejora 12): `graficos` (ruta del PNG → claves de sus fuentes, del manifiesto de gráficos) suma las
    fuentes de los gráficos que muestra la sección, igual que en el sitio."""
    lineas = md.split("\n")
    secciones, actual, en_codigo = [], [], False
    for ln in lineas:
        if ln.startswith("```"):
            en_codigo = not en_codigo
        if not en_codigo and re.match(r"^#{1,3} ", ln) and actual:
            secciones.append(actual)
            actual = []
        actual.append(ln)
    secciones.append(actual)
    out = []
    for sec in secciones:
        titulo = sec[0]
        cuerpo, en_codigo = [], False
        for ln in sec[1:]:
            if ln.startswith("```"):
                en_codigo = not en_codigo
                continue
            if not en_codigo and not ln.startswith("*Fuentes:"):
                cuerpo.append(re.sub(r"\(https?://[^)]*\)|https?://\S+", " ", ln))
        claves = fuentes_en_texto("\n".join(cuerpo)) if not any(x in titulo for x in sin) else []
        if graficos and not any(x in titulo for x in sin):
            imgs = re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", "\n".join(sec))
            extra = set().union(*[set(graficos.get(i.split("?")[0], [])) for i in imgs]) if imgs else set()
            claves = [c for c, *_ in FUENTES if c in set(claves) | extra]
        while sec and sec[-1].strip() == "":
            sec = sec[:-1]
        out.extend(sec)
        if claves:
            out += ["", f"*{renglon_fuentes(claves, 'md')}*"]
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def fuentes_en_texto(texto: str) -> list:
    """Claves de las fuentes que nombra un texto, en el orden del registro."""
    t = str(texto).lower()
    return [c for c, _, _, rx, _ in FUENTES if re.search(_patron(c, rx), t)]


def _fuentes_en_nombre(nombre: str) -> set:
    fichas = set(re.split(r"[^a-z0-9]+", str(nombre).lower()))
    return {c for c, _, _, _, fs in FUENTES if fichas & set(fs)}


def sellar_fuentes(df: pd.DataFrame, nombre: str, fuentes_archivo=None) -> pd.DataFrame:
    """Regla inmutable (ronda 21): la columna fuente_url de cada fila trae el enlace de TODAS las fuentes de las que
    vienen sus datos, detectadas en la propia fila: columnas con valor cuyo nombre lleva la ficha de la fuente (so_, gob_,
    ine_, dss_, clp → Banco Central) y textos de la fila que nombran la fuente. Si la fila no revela ninguna, se usa la
    fuente que nombra el archivo; si tampoco, el pipeline se detiene (nunca una fuente por defecto)."""
    out = df.drop(columns=["fuente_url"], errors="ignore").copy()
    de_archivo = set(fuentes_archivo) if fuentes_archivo else (_fuentes_en_nombre(Path(nombre).stem) if nombre else set())
    col_fuentes = {c: _fuentes_en_nombre(c) for c in out.columns}
    txt_cols = [c for c in out.columns if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
    urls = []
    for idx, r in out.iterrows():
        claves = set()
        for c, fs in col_fuentes.items():
            if fs and not pd.isna(r[c]):
                claves |= fs
        texto = " ".join("" if pd.isna(r[c]) else str(r[c]) for c in txt_cols)
        claves |= set(fuentes_en_texto(re.sub(r"https?://\S+|\b[\w.-]+\.(?:cl|com|co|net)\b", " ", texto)))
        # el Banco Central solo aporta el tipo de cambio: nunca es la fuente de los datos de la fila
        if not (claves - {"bcch"}):
            claves |= set(de_archivo)
        if not (claves - {"bcch"}):
            raise ValueError(f"{nombre}: la fila {idx} no permite saber de qué fuente vienen sus datos")
        urls.append(SEP_URLS.join(u for c, _, u, _, _ in FUENTES if c in claves))
    out["fuente_url"] = urls
    return out


def escribir_csv_publico(df: pd.DataFrame, ruta, fuentes=None, normalizar: bool = True) -> pd.DataFrame:
    """Única forma de escribir una tabla pública: sella fuente_url y escribe el CSV. `fuentes` declara la fuente de las
    filas que no la revelan por sí mismas (p. ej. {"gob"} en una tabla de agregados de Get on Board)."""
    # Las tablas de resumen se escriben con decimales uniformes (R99); los datos limpios fila a fila conservan la
    # precisión de su fuente (normalizar=False en la fase 3), para no alterar los cálculos que salen de ellos.
    sellado = normalizar_formato(sellar_fuentes(df, Path(ruta).name, fuentes))
    if normalizar:
        sellado = normalizar_decimales(sellado)
    sellado.to_csv(ruta, index=False, encoding="utf-8")
    return sellado


RX_COL_CLP = re.compile(r"(^|_)clp(_|$)", re.I)
RX_COL_PCT = re.compile(r"(^|_)(pct|porcentaje)(_|$)", re.I)
RX_COL_USD = re.compile(r"(^|_)usd(_|$)", re.I)
RX_COL_N = re.compile(r"^n$|^n_|_n$|_n_|^conteo|_conteo$|registros$", re.I)


RX_COL_BOOL = re.compile(r"^(cumple|es|tiene)_", re.I)


def normalizar_formato(df: pd.DataFrame) -> pd.DataFrame:
    """Regla R99 (ronda 23), para todas las tablas públicas, también las fila a fila: solo formato, sin cambiar ningún
    valor. Las banderas (cumple_*, es_*, tiene_*) que vienen como 0/1 (p. ej. desde SQL) se escriben True/False, como
    en el resto de las tablas; los montos en CLP y los conteos que son enteros se escriben sin «.0»."""
    out = df.copy()
    for c in out.columns:
        col = str(c)
        if not pd.api.types.is_numeric_dtype(out[c]) or pd.api.types.is_bool_dtype(out[c]):
            continue
        v = out[c].dropna()
        if RX_COL_BOOL.search(col) and len(v) and set(v.unique()) <= {0, 1}:
            out[c] = out[c].map(lambda x: None if pd.isna(x) else bool(x)).astype("boolean")
        elif (RX_COL_CLP.search(col) or (RX_COL_N.search(col) and not RX_COL_USD.search(col) and not RX_COL_PCT.search(col))) \
                and len(v) and (v.astype(float) % 1 == 0).all():
            out[c] = out[c].astype(float).astype("Int64")
    return out


def normalizar_decimales(df: pd.DataFrame) -> pd.DataFrame:
    """Regla R99 (ronda 22): la misma columna se escribe igual en todas las tablas públicas. Montos en CLP y conteos,
    enteros (sin «.0»); porcentajes y montos en USD, a lo más 2 decimales; con el redondeo único (redondear)."""
    from formato_dinero import redondear
    out = df.copy()
    for c in out.columns:
        if not pd.api.types.is_numeric_dtype(out[c]) or pd.api.types.is_bool_dtype(out[c]):
            continue
        col = str(c)
        if RX_COL_CLP.search(col):
            out[c] = redondear(out[c].astype(float), 0).astype("Int64")
        elif RX_COL_N.search(col) and not RX_COL_USD.search(col) and not RX_COL_PCT.search(col):
            v = out[c].astype(float)
            if (v.dropna() % 1 == 0).all():
                out[c] = v.astype("Int64")
        elif RX_COL_PCT.search(col) or RX_COL_USD.search(col):
            out[c] = redondear(out[c].astype(float), 2)
    return out

R49_MINMAX = re.compile(r"(^|_)(min|max|minimo|maximo)(_|$)", re.I)
R49_STATS = re.compile(r"^(mediana|median|p25|p75|amplitud|ic95|media|mean)", re.I)
R49_NCOLS = ("n", "n_salarios_validos", "n_total_salarios", "n_ofertas_con_salario_valido")
R49_MEDIA = re.compile(r"(^|_)(media|mean|avg|promedio)(_|$)")
N_MIN_CONTEO = 5
R49_COLS_GRUPO_OK = ("junior_trainee_semi_senior", "junior_trainee", "senior_lead", "semi_senior")


def nivel_publicable(seniority: str, alcance: str) -> str:
    """Chile Local: Junior + Trainee / Semi-Senior / Senior + Lead. Ofertas remotas: Junior + Trainee + Semi-Senior / Senior + Lead."""
    if seniority in ("Senior", "Lead"):
        return SENIOR_LEAD
    if alcance == CHILE_LOCAL or alcance in ("Híbrido", "Presencial"):
        return SEMI_SENIOR if seniority == "Semi-Senior" else JUNIOR_TRAINEE
    return RESTO


def nivel_publicable_2(seniority: str) -> str:
    """Total de Get on Board y modalidades: Junior + Trainee + Semi-Senior / Senior + Lead."""
    return SENIOR_LEAD if seniority in ("Senior", "Lead") else RESTO


def agregar_niveles(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "seniority_nivel" in out.columns and "alcance_geo" in out.columns:
        out["seniority_pub"] = [nivel_publicable(s, a) for s, a in zip(out["seniority_nivel"], out["alcance_geo"])]
    if "seniority_nivel" in out.columns:
        out["seniority_pub2"] = out["seniority_nivel"].map(nivel_publicable_2)
    return out


def suprimir_n_menor(df: pd.DataFrame, col_n: str = "n") -> pd.DataFrame:
    """Deja vacíos los estadísticos de sueldo de los grupos con N < N_MIN_ESTADISTICOS (solo se publica su N)."""
    out = df.copy()
    if col_n not in out.columns:
        for c in R49_NCOLS:
            if c in out.columns:
                col_n = c
                break
    if col_n not in out.columns:
        return out

    chicos = pd.to_numeric(out[col_n], errors="coerce") < N_MIN_ESTADISTICOS
    for c in out.columns:
        cl = str(c).lower()
        if cl.startswith(PREFIJOS_ESTADISTICOS):
            out[c] = out[c].where(~chicos)
    return out


N_MIN_INFERENCIA = 30


def motivo_vacio(campo: str, n, es_gob: bool) -> str:
    """Regla R96 (ronda 22): motivo único de cada celda vacía, para todas las piezas (explorador del sitio, descripciones
    de Kaggle, notas del Excel). Un vacío nunca se muestra como 0: se muestra este motivo.
    - Get on Board con N < 15: solo se publica el N (regla de publicación de los agregados).
    - Intervalos de confianza con N < 30: no se calculan (regla N ≥ 30 del estudio).
    - Get on Board con N ≥ 30: el IC 95% se calcula para las diferencias entre grupos, no para cada nivel.
    - Lo demás: sin dato en la fuente."""
    try:
        n = int(n)
    except (TypeError, ValueError):
        n = None
    if es_gob and n is not None and n < N_MIN_ESTADISTICOS and not str(campo).startswith(("n", "salto", "fuente")):
        return f"No se publica: N < {N_MIN_ESTADISTICOS}"
    if "ic95" in str(campo) and n is not None and n < N_MIN_INFERENCIA:
        return f"No se calcula: N < {N_MIN_INFERENCIA}"
    if "ic95" in str(campo) and es_gob:
        return "No se calcula por nivel: en Get on Board el IC 95% se calcula para las diferencias entre grupos"
    return "Sin dato"


def agregar_motivos(filas: list, campo_n: str, es_gob) -> list:
    """Agrega a cada fila un campo «motivos» con el motivo de cada valor vacío (ver motivo_vacio)."""
    for f in filas:
        gob = es_gob(f) if callable(es_gob) else bool(es_gob)
        m = {k: motivo_vacio(k, f.get(campo_n), gob) for k, v in f.items()
             if k not in ("motivos", "fuente_url") and (v is None or (isinstance(v, float) and v != v))}
        if m:
            f["motivos"] = m
    return filas


def detectar_url_fuente(texto: str) -> str:
    """Enlaces de las fuentes que nombra un texto (registro único); vacío si no nombra ninguna."""
    return SEP_URLS.join(URL_FUENTE[c] for c in fuentes_en_texto(texto))


def hacer_publicable(df: pd.DataFrame, es_mixta: bool = False, alcance: str | None = None) -> pd.DataFrame:
    """Deja publicable una tabla con datos de Get on Board:
    - agrupa los niveles si existen sueltos;
    - deja vacía toda cifra (salvo el N) de los grupos con N < 15;
    - en tablas solo de Get on Board, quita columnas de mínimo y máximo;
    - en tablas mixtas, deja vacías las celdas de mínimo y máximo de filas de Get on Board;
    - agrega fuente_url según la fuente de cada fila.
    """
    out = df.copy()
    cols = list(out.columns)

    # 1. Agrupar niveles en columnas de texto si hay seniority_nivel
    if "seniority_nivel" in cols:
        def _map_cl(s):
            if s in (SENIOR_LEAD, "Senior", "Lead"):
                return SENIOR_LEAD
            if s in (SEMI_SENIOR, "Semi-Senior"):
                return SEMI_SENIOR
            if s in (JUNIOR_TRAINEE, "Junior", "Trainee"):
                return JUNIOR_TRAINEE
            return str(s)

        def _map_gen(s):
            if s in (SENIOR_LEAD, "Senior", "Lead"):
                return SENIOR_LEAD
            if s in (RESTO, "Junior", "Trainee", "Semi-Senior", JUNIOR_TRAINEE, SEMI_SENIOR):
                return RESTO
            return str(s)

        def _map_row(r):
            s = r["seniority_nivel"]
            if pd.isna(s):
                return s  # celda vacía explicada en celdas_vacias.json; nunca el texto «nan»
            row_str = " ".join(str(r[c]) for c in r.index if c != "seniority_nivel").lower()
            es_cl = "chile local" in row_str or "híbrido" in row_str or "presencial" in row_str
            if alcance == CHILE_LOCAL or es_cl:
                return _map_cl(s)
            else:
                return _map_gen(s)

        out["seniority_nivel"] = out.apply(_map_row, axis=1)

    # 2. Mínimos y máximos
    minmax_cols = [c for c in cols if R49_MINMAX.search(str(c).strip().lower())]
    if minmax_cols:
        if not es_mixta:
            out = out.drop(columns=minmax_cols)
        else:
            # En tabla mixta, vaciar solo filas de Get on Board
            txt_cols = [c for c in cols if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
            for idx, r in out.iterrows():
                row_txt = " ".join(str(r[c]) for c in txt_cols).lower()
                if "get on board" in row_txt or "gob" in row_txt:
                    for mc in minmax_cols:
                        out.at[idx, mc] = np.nan

    # 2b. Promedios: en Get on Board no se publican (sumando y restando promedios de grupos que se solapan se deduce el
    # promedio de un grupo chico, p. ej. tecnología × Junior + Trainee + Semi-Senior con N = 11). Las medianas no suman.
    media_cols = [c for c in out.columns if R49_MEDIA.search(str(c).strip().lower())]
    if media_cols:
        if not es_mixta:
            out = out.drop(columns=media_cols)
        else:
            txt_cols = [c for c in out.columns if out[c].dtype == object or pd.api.types.is_string_dtype(out[c])]
            for idx, r in out.iterrows():
                row_txt = " ".join(str(r[c]) for c in txt_cols).lower()
                if "get on board" in row_txt or re.search(r"\bgob\b", row_txt):
                    for mc in media_cols:
                        out.at[idx, mc] = np.nan

    # 2c. Conteos de ofertas por tecnología y segmento: una celda de 1 a 4 ofertas se publica vacía («< 5»), igual que su
    # porcentaje, y también la celda complementaria del otro alcance (si no, se deduce restando del total).
    pares = [("n_gob_chile_local", "pct_gob_chile_local"), ("n_gob_remoto", "pct_gob_remoto")]
    if all(c in out.columns for c, _ in pares):
        chico = lambda c: pd.to_numeric(out[c], errors="coerce").between(1, N_MIN_CONTEO - 1)
        alguno = chico("n_gob_chile_local") | chico("n_gob_remoto")
        for c, pc in pares:
            out[c] = out[c].where(~alguno)
            if pc in out.columns:
                out[pc] = out[pc].where(~alguno)
    for c, pc in (("gob_n_ofertas", "pct_demanda_gob_total"),):
        if c in out.columns:
            m = pd.to_numeric(out[c], errors="coerce").between(1, N_MIN_CONTEO - 1)
            out[c] = out[c].where(~m)
            if pc in out.columns:
                out[pc] = out[pc].where(~m)
            for c2, pc2 in pares:
                if c2 in out.columns:
                    out[c2] = out[c2].where(~m)
                    if pc2 in out.columns:
                        out[pc2] = out[pc2].where(~m)

    # 3. Suprimir cifras con N < 15 y descartar grupos de 1 a 4
    col_n = next((c for c in cols if str(c).strip().lower() in R49_NCOLS), None)
    if col_n is not None:
        if not es_mixta:
            n_vals = pd.to_numeric(out[col_n], errors="coerce")
            out = out[~((n_vals >= 1) & (n_vals <= 4))].copy()
        conteo = lambda cl: cl in R49_NCOLS or cl.startswith(("n_", "total_", "cumple", "es_", "anio", "work_year")) or cl in ("n",)
        num_cols = [c for c in out.columns if not conteo(str(c).strip().lower()) and pd.api.types.is_numeric_dtype(out[c])]
        for c in num_cols:
            cl = str(c).strip().lower()
            grp = next((g for g in R49_COLS_GRUPO_OK if g in cl), None)
            nc = f"n_{grp}" if grp and f"n_{grp}" in out.columns else col_n
            n_comp = pd.to_numeric(out[nc], errors="coerce")
            chicos = n_comp < N_MIN_ESTADISTICOS
            if chicos.any():
                out[c] = out[c].where(~chicos)

    # 4. fuente_url: se sella al escribir (escribir_csv_publico), con todas las fuentes de cada fila
    return out


def json_estricto(obj):
    """Convierte NaN/inf en null en cualquier estructura (regla R88, ronda 21): un archivo JSON público debe ser JSON
    estricto, que cualquier lector acepte; NaN no existe en el estándar JSON."""
    import math
    if isinstance(obj, dict):
        return {k: json_estricto(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_estricto(v) for v in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    if hasattr(obj, "item") and not isinstance(obj, (str, bytes)):
        try:
            return json_estricto(obj.item())
        except (ValueError, AttributeError):
            return obj
    return obj


def volcar_json(obj, f) -> None:
    """Única forma de escribir JSON en el pipeline: estricto (sin NaN) y en UTF-8 legible."""
    import json
    json.dump(json_estricto(obj), f, ensure_ascii=False, indent=2, allow_nan=False)
