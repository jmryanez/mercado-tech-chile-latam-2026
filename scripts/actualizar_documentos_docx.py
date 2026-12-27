#!/usr/bin/env python3
"""
scripts/actualizar_documentos_docx.py
Renderiza todos los documentos .docx del portafolio a partir de sus plantillas
en scripts/plantillas/ sustituyendo los marcadores {{clave}} con las cifras oficiales.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
import sys
import docx
from docx.shared import Pt
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from politica_publicacion import FUENTES, CREDITO_FUENTE, URL_FUENTE, cita_texto, exigir_urls_seguras, fuentes_en_texto  # noqa: E402
PLANTILLAS_DIR = ROOT / "scripts" / "plantillas"
CIFRAS_PATH = ROOT / "04_Fase_Analizar_Analyze" / "resumenes" / "cifras_oficiales.json"

RX_MARCA = re.compile(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}")
# Hojas del Excel que el libro publicado en Tableau Public usa como fuentes de datos (capturadas en su editor)
HOJAS_TABLERO = json.loads((ROOT / "scripts" / "tableau_fuentes_de_datos.json").read_text(encoding="utf-8"))["hojas"]
ROL_TABLERO = "Fuente de datos del libro publicado en Tableau Public. "
ROL_COMPLEMENTARIA = "Hoja de consulta (el libro publicado en Tableau Public no la usa). "
# Textos de las pestañas publicadas del tablero (capturados en sus vistas públicas): de ahí sale la descripción de
# lo que muestra cada pestaña, para que el documento 05 no describa visuales que el tablero no tiene
TEXTOS_TABLERO = json.loads((ROOT / "scripts" / "tableau_textos_publicados.json").read_text(encoding="utf-8"))
NOMBRES_PESTANAS = {"1": "Brecha de habilidades y salarios", "2": "Experiencia, modalidad y mapa LatAm"}


def describir_pestanas_del_tablero() -> str:
    """«Pestaña 1 'Brecha…' (KPIs superiores; «título del gráfico»; …) y Pestaña 2 '…' (…)», con los títulos de los
    gráficos tal como se capturaron en las vistas públicas (el primer texto es el título de la pestaña y el segundo,
    los KPIs o las fuentes)."""
    partes = []
    for num, textos in sorted(TEXTOS_TABLERO["pestanas"].items()):
        if num not in NOMBRES_PESTANAS:
            raise ValueError(f"La captura del tablero trae una pestaña {num} sin nombre en NOMBRES_PESTANAS")
        elementos = [] if textos[1].startswith("Fuentes:") else ["KPIs superiores"]
        elementos += [f"«{t.split(chr(10))[0].strip()}»" for t in textos[2:]]
        partes.append(f"Pestaña {num} '{NOMBRES_PESTANAS[num]}' ({'; '.join(elementos)})")
    return " y ".join(partes)


def render_texto(texto: str, cifras: dict) -> str:
    def _rep(m: re.Match) -> str:
        clave_completa = m.group(1).strip()
        partes = clave_completa.split(".")
        c = partes[0]
        if c not in cifras:
            raise ValueError(f"Marcador no existe en cifras_oficiales: {m.group(0)}")
        obj = cifras[c]
        if len(partes) == 1:
            if isinstance(obj, dict):
                if "str" in obj:
                    return str(obj["str"])
                if "val" in obj:
                    return str(obj["val"])
                raise ValueError(f"Clave {c} no tiene campo 'str' ni 'val'")
            return str(obj)
        campo = partes[1]
        if isinstance(obj, dict):
            if campo in obj:
                return str(obj[campo])
            raise ValueError(f"Clave {c} no tiene el campo '{campo}' (disponibles: {list(obj.keys())})")
        val_attr = getattr(obj, campo, None)
        if val_attr is not None:
            return str(val_attr)
        raise ValueError(f"Clave {c} no tiene atributo ni campo '{campo}'")

    res = RX_MARCA.sub(_rep, texto)
    if "{{" in res or "}}" in res:
        raise ValueError(f"Quedó marcador sin reemplazar en texto: {res[:120]}...")
    return res


def _es_titulo(p_el) -> bool:
    estilo = p_el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    v = (estilo.get(qn("w:val")) if estilo is not None else "") or ""
    return v.lower().startswith(("heading", "titulo", "título", "title"))


def _texto_elemento(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _parrafo_fuentes(doc, claves):
    """Párrafo «Fuentes: …» con un hipervínculo real por fuente (nombre enlazado + crédito)."""
    p = OxmlElement("w:p")
    def run(texto, enlace=False):
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "18"); rpr.append(sz)
        it = OxmlElement("w:i"); rpr.append(it)
        if enlace:
            u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
            col = OxmlElement("w:color"); col.set(qn("w:val"), "0563C1"); rpr.append(col)
        r.append(rpr)
        t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = texto; r.append(t)
        return r
    p.append(run("Fuentes: "))
    primero = True
    for c, n, u, _, _ in FUENTES:
        if c not in claves:
            continue
        if not primero:
            p.append(run(" • "))
        primero = False
        rid = doc.part.relate_to(u, RT.HYPERLINK, is_external=True)
        h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
        h.append(run(n, enlace=True))
        p.append(h)
        p.append(run(f": {URL_FUENTE[c]} ({CREDITO_FUENTE[c]})"))  # R108: «: URL (crédito)», la URL seguida de un espacio
    p.append(run("."))
    return p


# Títulos de los documentos: el generador les da su estilo, así se ven como títulos, arman el panel de navegación de Word
# y cada sección lleva sus fuentes (sin estilo, un documento entero contaba como una sola sección)
LARGO_MAXIMO_TITULO = 130
RX_TITULOS = (
    ("Heading 1", re.compile(r"^(?:v\d[\d.]* \(.*?\) - )?(?:FASE \d: |Fase \d: |ALCANCE DEL TRABAJO|DIARIO DE DATOS)")),
    ("Heading 2", re.compile(r"^(?:\d+\. |Entrada \d+: |Definición Oficial de N, |Revisiones del Alcance )")),
    ("Heading 3", re.compile(r"^(?:\d+\.\d+ |Estratificación por )")),
)


def dar_estilo_a_titulos(doc) -> None:
    for p in doc.paragraphs:
        texto = p.text.strip()
        if p.style.name != "Normal" or len(texto) > LARGO_MAXIMO_TITULO or texto.endswith("."):
            continue
        for estilo, rx in RX_TITULOS:
            if rx.search(texto):
                p.style = doc.styles[estilo]
                break


def declarar_idioma_y_titulo(doc) -> None:
    """Español de Chile (con inglés, Word subraya cada palabra como falta) y título del documento en sus propiedades."""
    for lang in doc.styles.element.iter(qn("w:lang")):
        lang.set(qn("w:val"), "es-CL")
    doc.core_properties.language = "es-CL"
    doc.core_properties.title = next(p.text for p in doc.paragraphs if p.style.name == "Heading 1")
    doc.core_properties.comments = ""


def agregar_fuentes_por_seccion(doc) -> None:
    """Regla R81 (ronda 22): cada sección del documento (de un título al siguiente) que nombra una fuente termina con
    su renglón «Fuentes:» con enlace, como los bloques del sitio, las celdas del cuaderno y las secciones del README."""
    cuerpo = doc.element.body
    hijos = [e for e in cuerpo.iterchildren() if e.tag in (qn("w:p"), qn("w:tbl"))]
    secciones, actual = [], []
    for e in hijos:
        if e.tag == qn("w:p") and _es_titulo(e) and actual:
            secciones.append(actual)
            actual = []
        actual.append(e)
    if actual:
        secciones.append(actual)
    for sec in secciones:
        texto = re.sub(r"https?://\S+", " ", " ".join(_texto_elemento(e) for e in sec))
        claves = fuentes_en_texto(texto)
        if claves:
            sec[-1].addnext(_parrafo_fuentes(doc, claves))


MARGEN_CELDA_PT = 12.0  # márgenes laterales de la celda (5,4 pt por lado) y holgura
LETRA = FontProperties(family="DejaVu Sans", weight="bold")  # más ancha que la del documento: la medida es conservadora
RX_TECNICO = re.compile(r"[/_\\@]|https?:|\.(?:csv|json|py|xlsx|docx|png|ipynb|com|cl)\b|[a-z][A-Z]|.{26,}")
# «Chile/Remoto» no es una ruta: tampoco se parte
RX_CON_BARRA = re.compile(r"[(«\"'\[]*[^\W\d_]{2,}(?:/[^\W\d_]{2,})+[)»\"'\],.;:]*")
MARCA_PESTANAS = "[[PESTANAS_DEL_TABLERO]]"


def poner_pestanas_del_tablero(doc, nombre: str) -> None:
    """Reemplaza la marca [[PESTANAS_DEL_TABLERO]] de la plantilla por la descripción de las pestañas publicadas (no es
    una cifra: no va en cifras_oficiales.json). Se detiene si la marca queda partida entre runs o sin reemplazar."""
    for p in doc.paragraphs:
        for r in p.runs:
            if MARCA_PESTANAS in r.text:
                r.text = r.text.replace(MARCA_PESTANAS, describir_pestanas_del_tablero())
        if MARCA_PESTANAS in p.text:
            raise ValueError(f"{nombre}: la marca {MARCA_PESTANAS} quedó partida entre runs y no se reemplazó")


def rotular_hojas_del_tablero(doc, nombre: str) -> None:
    """En la tabla «Hoja del Archivo Excel» antepone a cada hoja su rol real, leído de
    scripts/tableau_fuentes_de_datos.json: la plantilla describe solo el contenido de la hoja, así ningún documento
    puede decir que el tablero usa una hoja que no está entre sus fuentes de datos (lo encontró la revisión independiente)."""
    tablas = [t for t in doc.tables
              if t.rows and t.rows[0].cells[0].text.strip().lower().startswith("hoja del archivo excel")]
    if not tablas:
        return
    listadas = []
    for fila in [f for t in tablas for f in t.rows[1:]]:
        hoja = fila.cells[0].text.strip()
        listadas.append(hoja)
        p = fila.cells[1].paragraphs[0]
        prefijo = ROL_TABLERO if hoja in HOJAS_TABLERO else ROL_COMPLEMENTARIA
        if p.runs:
            p.runs[0].text = prefijo + p.runs[0].text
        else:
            p.add_run(prefijo)
    faltan = [h for h in HOJAS_TABLERO if h not in set(listadas)]
    if faltan:
        raise ValueError(f"{nombre}: la tabla de hojas no trae hojas que usa el tablero de Tableau Public: {faltan}")


def poner_version(doc, cifras: dict) -> None:
    """Versión del estudio en el primer párrafo de cada documento (decisión D1); el SOW y la bitácora ya la traen."""
    version = cifras["meta_version"]["str"]
    if not any(version in p.text for p in doc.paragraphs[:4]):
        p = doc.paragraphs[0].insert_paragraph_before(f"Versión del estudio: v{version} ({cifras['meta_fecha_estudio']['str']})")
        p.runs[0].font.size = Pt(9)


def ajustar_columnas(doc) -> None:
    """Reparte el ancho de cada tabla para que ninguna palabra ni número quede partido (decisión D8): cada columna recibe
    al menos el ancho de su pieza más larga y el resto se reparte según el texto; si no cabe, baja el tamaño de letra."""
    seccion = doc.sections[0]
    util = (seccion.page_width - seccion.left_margin - seccion.right_margin) / 12700  # puntos
    for t in doc.tables:
        ncol = len(t.columns)
        if ncol < 2 or any(len(f.cells) != ncol for f in t.rows):
            continue
        for tam in (None, 9, 8.5, 8, 7.5, 7, 6.5):
            minimos, pesos = [0.0] * ncol, [1.0] * ncol
            for fila in t.rows:
                for i, c in enumerate(fila.cells):
                    for p in c.paragraphs:
                        base = p.style.font.size.pt if p.style.font.size else 11
                        # la pieza se mide en el párrafo: puede estar repartida en varios tramos («(+» y «$120,50»)
                        pt = tam or max((r.font.size.pt if r.font.size else base for r in p.runs), default=base)
                        for pieza in p.text.split():
                            if RX_CON_BARRA.fullmatch(pieza) or not RX_TECNICO.search(pieza):
                                ancho = TextPath((0, 0), pieza, size=pt, prop=LETRA).get_extents().width
                                minimos[i] = max(minimos[i], ancho + MARGEN_CELDA_PT)
                    pesos[i] += len(c.text)
            if sum(minimos) <= util:
                break
        else:
            raise ValueError(f"una tabla de {ncol} columnas no cabe sin partir palabras: {t.rows[0].cells[0].text[:40]}")
        libre = util - sum(minimos)
        anchos = [m + libre * w / sum(pesos) for m, w in zip(minimos, pesos)]
        t.autofit = False
        for i, a in enumerate(anchos):
            t.columns[i].width = Pt(a)
            for fila in t.rows:
                fila.cells[i].width = Pt(a)
        if tam:
            for fila in t.rows:
                for c in fila.cells:
                    for p in c.paragraphs:
                        for r in p.runs:
                            r.font.size = Pt(tam)


def render_documento(origen: Path, destino: Path, cifras: dict) -> None:
    doc = docx.Document(str(origen))
    for p in doc.paragraphs:
        if "{{" in p.text:
            p.text = render_texto(p.text, cifras)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    if "{{" in p.text:
                        p.text = render_texto(p.text, cifras)
    rotular_hojas_del_tablero(doc, destino.name)
    poner_pestanas_del_tablero(doc, destino.name)
    poner_version(doc, cifras)
    dar_estilo_a_titulos(doc)
    ajustar_columnas(doc)
    agregar_fuentes_por_seccion(doc)
    # Atribución que exigen los términos de la API pública de Get on Board (regla R42 del validador)
    textos = [p.text for p in doc.paragraphs] + [c.text for t in doc.tables for row in t.rows for c in row.cells]
    if any("Get on Board" in x for x in textos):
        doc.add_paragraph(f"Fuente de las ofertas: {cita_texto('gob')}. Por los términos de "
                          "su API, este documento y el repositorio publican solo estadísticas agregadas de esas ofertas.")
    # R108: ningún texto del documento (cuerpo, tablas, encabezados y pies) deja una URL con puntuación pegada
    _todo = [p.text for p in doc.paragraphs] + [c.text for t in doc.tables for row in t.rows for c in row.cells]
    for sec in doc.sections:
        _todo += [p.text for p in sec.header.paragraphs] + [p.text for p in sec.footer.paragraphs]
    exigir_urls_seguras("\n".join(_todo), f"docx {destino.name}")
    doc.core_properties.author = "Manuel Yáñez Orellana"
    declarar_idioma_y_titulo(doc)
    destino.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(destino))


def main() -> None:
    if not CIFRAS_PATH.exists():
        raise FileNotFoundError(f"No existe {CIFRAS_PATH}")
    with open(CIFRAS_PATH, "r", encoding="utf-8") as f:
        cifras = json.load(f)

    archivos_docx = [
        "01_Fase_Preguntar_Ask/01_Declaracion_Tarea_Empresarial.docx",
        "01_Fase_Preguntar_Ask/01_Alcance_del_Trabajo_SOW.docx",
        "02_Fase_Preparar_Prepare/02_Descripcion_Fuentes_y_ROCCC.docx",
        "03_Fase_Procesar_Process/03_Documentacion_Limpieza_y_Changelog.docx",
        "04_Fase_Analizar_Analyze/04_Resumen_Analisis_SQL_y_Python.docx",
        "05_Fase_Compartir_Share/05_Diseno_Visual_Tableau_y_Presentacion.docx",
        "06_Fase_Actuar_Act/06_Plan_de_Accion_y_Conclusiones_Finales.docx",
        "DIARIO_DE_DATOS_BITACORA.docx",
    ]

    for rel in archivos_docx:
        origen = PLANTILLAS_DIR / rel
        destino = ROOT / rel
        if not origen.exists():
            print(f"[WARN] No existe plantilla: {origen}")
            continue
        render_documento(origen, destino, cifras)
        print(f"[OK] {rel} renderizado exitosamente desde plantilla.")


if __name__ == "__main__":
    main()
