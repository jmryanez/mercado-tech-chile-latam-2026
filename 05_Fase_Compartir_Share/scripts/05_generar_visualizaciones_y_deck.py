"""
Fase 5: Compartir (Share) — Visualizaciones Accesibles, Paquete Cuaderno Reproducible y Deck Ejecutivo (~30 min)
Certificado Profesional de Análisis de Datos de Google • Cursos 6 y 8 (Caso Práctico: Mercado Tech Chile y LatAm)

Reglas de Oro del Proyecto (v1.7.0):
1. Cero cifras escritas a mano: todas provienen de cifras_oficiales.json.
2. Formato es-CL en todos los ejes numéricos (FuncFormatter: $ con punto para miles, coma decimal, pp para márgenes).
3. Visual 1: tecnologías sobre la meta de demanda, con error en pp.
4. Visual 2: Etiquetas sin solapamiento, leyenda en ambos paneles, líneas de referencia con medianas calculadas.
5. Visual 3: Título dinámico desde datos (sin 'tracciona').
6. Visual 4: Bandas salariales p25–p75 con control N ≥ 30.
7. Visual 5: Referencia oficial INE exclusiva para Chile Local; análisis de causalidad.
8. Visual 6: Países LatAm con IC 95% bootstrap; sin afirmar posiciones de Chile en un ranking; panel B sin solapamiento.
9. Visual 7: DSS residentes en EE.UU. con línea punteada en N < 30 y etiqueta 'Small N=0'.
10. Deck PDF: 14 diapositivas, cuerpo >= 14 pt, limitaciones antes de recomendaciones, slide de indicadores y preguntas de cierre.
"""

from __future__ import annotations

import json
import re
import shutil
import zipfile
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # mismo dibujo en cualquier sistema: el backend nativo de macOS mide los textos distinto
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.colors as mcolors
import matplotlib.ticker as mtick
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from openpyxl.styles import Alignment
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from politica_publicacion import patron_bcch, volcar_json, FUENTES, CREDITO_FUENTE, NOMBRE_FUENTE, cita_texto, renglon_texto, exigir_urls_seguras, SENIOR_LEAD, RESTO, URL_DSS, URL_FUENTE, URL_GOB, URL_SO, sellar_fuentes, suprimir_n_menor  # noqa: E402
import celdas_vacias  # noqa: E402
from formato_dinero import dinero, numero, redondear  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.collections import LineCollection, PathCollection

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CLEAN_DIR = BASE_DIR / "03_Fase_Procesar_Process" / "datos_limpios_processed"
RES_DIR = BASE_DIR / "04_Fase_Analizar_Analyze" / "resumenes"
SHARE_DIR = BASE_DIR / "05_Fase_Compartir_Share"
VIZ_DIR = SHARE_DIR / "visualizaciones"
VIZ_DIR.mkdir(parents=True, exist_ok=True)
DESC_DIR = BASE_DIR / "descargas"
DESC_DIR.mkdir(parents=True, exist_ok=True)

# Cargar cifras oficiales maestras
with open(RES_DIR / "cifras_oficiales.json", "r", encoding="utf-8") as f:
    CIFRAS = json.load(f)

# Paleta azul/naranja + Neutros de alto contraste (accesible para daltonismo • Curso 6 Mód. 2)
NAVY = "#1B365D"
BLUE = "#0072B2"
ORANGE = "#D55E00"
AMBER = "#E69F00"
TEAL = "#009E73"
GRAY_DARK = "#334155"
GRAY_MID = "#64748B"
GRAY_LIGHT = "#CBD5E1"
BG_PANEL = "#F8FAFC"
# Ronda 25 (revisión del plan, corrección 13): el naranja y el verde azulado de la paleta Okabe-Ito sirven para barras,
# líneas y bordes, pero como TEXTO sobre fondo claro no llegan al contraste mínimo WCAG AA de 4,5:1 (naranja 3,87;
# verde azulado 3,42). Todo texto sobre fondo claro usa estas variantes oscuras del mismo tono (≥ 5:1 sobre blanco y
# sobre BG_PANEL); el validador externo (R117) mide el contraste del texto en el PDF y en og_image.
ORANGE_TEXTO = "#B34700"
TEAL_TEXTO = "#00785A"
COLOR_TEXTO = {ORANGE: ORANGE_TEXTO, TEAL: TEAL_TEXTO}

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = GRAY_LIGHT
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["text.parse_math"] = False


# Formatters es-CL
def fmt_es_num(val, decimals=1):
    if val is None or np.isnan(val):
        return ""
    return numero(val, decimals)


META_STR = CIFRAS["meta_mejora_pct"]["str"]
META_PCT = float(CIFRAS["meta_mejora_pct"]["val"])  # línea meta del gráfico 01
DESPEJE_USD = 115  # aire (en USD del eje) entre una barra del gráfico 04 y su etiqueta
DESPEJE_TAPA_PT = 7.0  # aire entre la tapa de una barra de error y su rótulo (más que los 5 pt de holgura)
MARGEN_IZQ_ANIOS = 0.6  # gráfico 07: espacio (en años) a la izquierda del primer año
MARGEN_DER_ANIOS = 0.2  # y a la derecha del último
DESPEJE_PCT = 0.7  # aire (en puntos porcentuales del eje) entre una etiqueta y lo que rotula
_P1_META = pd.read_csv(RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv").sort_values("pct_demanda_gob_total", ascending=False)
_P1_META = _P1_META[_P1_META["pct_demanda_gob_total"] >= float(CIFRAS["meta_mejora_pct"]["val"])]
N_TOP_META = len(_P1_META)
DENOMINADOR_P1 = {"gob_n_ofertas": "gob_total_scope", "so_n_chile": "so_chile_total", "so_n_latam": "so_latam_total"}


def pct_exacto(fila, col_n: str) -> float:
    """Porcentaje desde el conteo y su denominador: los % del CSV ya van a 2 decimales y redondearlos otra vez a 1
    daba 8,3% donde 56/679 = 8,247% es 8,2%."""
    return 100.0 * float(fila[col_n]) / float(CIFRAS[DENOMINADOR_P1[col_n]]["val"])


_ITEMS_META = [f"{r.tecnologia} ({fmt_es_num(pct_exacto(r._asdict(), 'gob_n_ofertas'), 1)}%)" for r in _P1_META.itertuples()]
LISTA_TOP_META = ", ".join(_ITEMS_META[:-1]) + (" y " if len(_ITEMS_META) > 1 else "") + _ITEMS_META[-1]


def fmt_es_usd(val, decimals=0):
    if val is None or np.isnan(val):
        return ""
    return dinero(val, decimals)


def fmt_es_pct(val, decimals=1):
    return f"{fmt_es_num(val, decimals)}%"


def axis_fmt_usd(x, pos):
    return dinero(x)


def axis_fmt_pct(x, pos):
    return f"{numero(x, 0)}%"


def estilizar_ejes(ax, grid_axis: str = "x") -> None:
    """Optimiza la relación datos-tinta eliminando bordes superfluos (Curso 6, Mód. 2)."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis in ("x", "both"):
        ax.xaxis.grid(True, linestyle="--", alpha=0.45, color=GRAY_LIGHT, zorder=0)
    if grid_axis in ("y", "both"):
        ax.yaxis.grid(True, linestyle="--", alpha=0.45, color=GRAY_LIGHT, zorder=0)
    ax.set_axisbelow(True)


FUENTE_GOB = f"Fuente de las ofertas: {cita_texto('gob')}."  # ronda 25: el crédito del registro, con el corte
URL_TABLEAU = "https://public.tableau.com/app/profile/manuel.y.ez/viz/MercadoTechChileyLatAm2024-2026/1_Brechadehabilidadesysalarios"
URL_SITIO = "https://jmryanez.github.io/mercado-tech-chile-latam-2026/"
FUENTE_SO = f"Fuente de la encuesta: {cita_texto('so')}."


def plan_de_accion():
    """El plan de acción tiene una sola fuente: la tabla del README (plantilla). La presentación la copia tal cual,
    con los marcadores {{clave.campo}} resueltos desde cifras_oficiales.json, para que nunca difiera del resto."""
    plantilla = (BASE_DIR / "scripts" / "plantillas" / "README.md").read_text(encoding="utf-8")
    filas = re.findall(r"^\| \*\*(\d)\*\* \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$", plantilla, flags=re.M)
    if len(filas) != 3:
        raise RuntimeError(f"README: la tabla del plan de acción debe tener 3 filas (tiene {len(filas)})")
    res = lambda t: re.sub(r"\{\{(\w+)\.(\w+)\}\}", lambda m: str(CIFRAS[m.group(1)][m.group(2)]), t)
    return [{"que": res(q), "quien": res(w), "cuando": res(c), "kpi": res(k)} for _, q, w, c, k in filas]


def pie_fuente(fig, texto: str, gob: bool = False, so: bool = False) -> None:
    """Pie del gráfico. Con gob=True agrega la atribución que exigen los términos de la API de Get on Board (regla R42);
    con so=True, el enlace a la encuesta de Stack Overflow (todo gráfico con datos de Stack Overflow lo lleva, regla R72)."""
    t = texto + (f"  {FUENTE_GOB}" if gob else "") + (f"  {FUENTE_SO}" if so else "")
    # corte de línea calculado con el ancho de la figura (wrap=True de matplotlib dejaba el final fuera del borde)
    ancho = int(fig.get_figwidth() * 72 * 0.95 / (8.8 * 0.56))
    fig._pie_fuente = fig.text(0.02, 0.012, "\n".join(envolver_lineas(t, ancho)), fontsize=8.8, color=GRAY_MID, ha="left", va="bottom")


def leyenda_bajo_titulo_x(fig, ax, leyenda, x: float) -> None:
    """Ubica la leyenda justo bajo el título del eje X medido (no a una distancia tecleada en coordenadas del eje)."""
    fig.canvas.draw()
    bb = ax.xaxis.label.get_window_extent(fig.canvas.get_renderer())
    y = ax.transAxes.inverted().transform((0, bb.y0 - 4))[1]
    leyenda.set_bbox_to_anchor((x, y), transform=ax.transAxes)


def ajustar_con_pie(fig, arriba: float) -> None:
    """Deja el área de los gráficos por encima del pie de fuente medido (no con un margen fijo tecleado), para que el
    título del eje X y los rótulos nunca queden encima del pie."""
    fig.canvas.draw()
    alto_pie = fig._pie_fuente.get_window_extent(fig.canvas.get_renderer()).y1 / fig.bbox.height
    plt.tight_layout(rect=[0, alto_pie + 0.012, 1, arriba])


def _cajas_texto(fig):
    """Cajas en píxeles de todos los textos visibles de la figura. Las etiquetas de los ejes de cada eje cuentan como
    un solo bloque (no se comparan entre sí), y la leyenda también."""
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    cajas = []

    def _agregar(nombre, artista):
        if artista is None or not artista.get_visible():
            return
        if hasattr(artista, "get_text") and not str(artista.get_text()).strip():
            return
        try:
            bb = artista.get_window_extent(rend)
        except Exception:
            return
        if bb.width > 0 and bb.height > 0:
            cajas.append((nombre, str(getattr(artista, "get_text", lambda: "leyenda")())[:60], bb))

    for t in fig.texts:
        _agregar("texto de la figura", t)
    for ax in fig.axes:
        for t in ax.texts:
            _agregar("texto del gráfico", t)
        _agregar("título del panel", ax.title)
        if ax.axison:
            _agregar("título del eje X", ax.xaxis.label)
            _agregar("título del eje Y", ax.yaxis.label)
        if not ax.axison:
            # imagen incrustada (un gráfico PNG pegado en una diapositiva): ningún texto puede montarse sobre ella
            # (regla R82, ronda 21: el pie de la diapositiva 8 quedaba bajo el Visual 5 y el control no lo veía)
            for im in ax.images:
                cajas.append(("imagen incrustada", "imagen", im.get_window_extent(rend)))
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            cajas.append(("leyenda", "leyenda", leg.get_window_extent(rend)))
        for eje, nombre in (((ax.xaxis, "rótulos del eje X"), (ax.yaxis, "rótulos del eje Y")) if ax.axison else ()):
            v0, v1 = sorted(eje.get_view_interval())
            bbs = [tl.get_window_extent(rend) for loc, tl in zip(eje.get_ticklocs(), eje.get_ticklabels())
                   if tl.get_visible() and tl.get_text().strip() and v0 - 1e-9 <= loc <= v1 + 1e-9]  # solo los rótulos dibujados
            if bbs:
                from matplotlib.transforms import Bbox
                cajas.append((nombre, nombre, Bbox.union(bbs)))
    return cajas


# Fuentes de cada diapositiva: se detectan en su propio texto (y en los gráficos que incrusta), de modo que toda
# diapositiva con datos de una fuente lleva su enlace (regla R76, ronda 20)
# R108 (ronda 24): la cita sale del registro único (cita_texto), con la URL seguida de un espacio
_FUENTES_DIAPO = [
    ("gob", r"Get on Board|\bGOB\b", cita_texto("gob")),
    ("so", r"Stack Overflow|\bSO\b", cita_texto("so")),
    ("dss", r"Data Science Salaries|\bDSS\b", cita_texto("dss")),
    ("ine", r"\bINE\b", cita_texto("ine")),
    ("bcch", r"BCCh|Dólar Observado", cita_texto("bcch")),
]


# Los nombres de grupo no se parten entre líneas (ronda 22): «Senior o Lead» partido en «Senior» / «o Lead» se lee como
# un nivel suelto (regla R61). Se unen con espacio duro antes de cortar líneas.
GRUPOS_SIN_CORTE = ("Junior + Trainee + Semi-Senior", "Junior + Trainee", "Senior + Lead", "Senior o Lead", "Chile Local",
                    "Remoto Local", "Remoto Total", "Remoto sin país declarado")


def _sin_corte(t: str) -> str:
    for g in GRUPOS_SIN_CORTE:
        t = t.replace(g, g.replace(" ", "\u00a0"))
    return t


# R108 (ronda 24): una URL nunca se parte entre líneas (textwrap cortaba «…/data-» / «science-salaries» en los
# guiones); ni en los guiones ni en palabras largas. Todo texto dibujado pasa además por exigir_urls_seguras.
_SIN_PARTIR = {"break_on_hyphens": False, "break_long_words": False}


def envolver(t: str, width: int = 70, **kw) -> str:
    return textwrap.fill(exigir_urls_seguras(_sin_corte(t), "texto dibujado"), width, **{**_SIN_PARTIR, **kw})


def envolver_lineas(t: str, width: int = 70, **kw) -> list:
    return textwrap.wrap(exigir_urls_seguras(_sin_corte(t), "texto dibujado"), width, **{**_SIN_PARTIR, **kw})


FUENTES_PNG = {}  # fuentes que nombra cada PNG (las hereda la diapositiva que lo incrusta)
# Fracción superior de cada PNG que ocupa su título: la diapositiva que lo incrusta ya trae ese título en su
# encabezado y lo recorta, para no repetirlo dos veces en la misma lámina (auditoría externa, m7).
RECORTE_TITULO_PNG = {}
CAJAS_IMAGEN = {}  # cajas de texto de og_image y de la portada de Kaggle (regla R117 del validador: contraste medido en la imagen)
GEOMETRIA_FIG = {}  # obstáculos que midió verificar_sin_solapes en cada PNG (barras, bigotes, líneas de referencia, marcadores)
MARCAS_EJE = {}  # montos de las escalas: su moneda va en el título del eje (decisión D6)
TEXTOS_FIG = {}  # todos los textos dibujados en cada PNG (regla R98: cada monto escrito debe salir de los datos publicados)


def marcas_de_eje(fig) -> list:
    """Marcas «$…» de las escalas cuyo título de eje (o de panel) dice USD o CLP."""
    out = []
    for ax in fig.axes:
        for eje, titulo in ((ax.xaxis, ax.get_xlabel()), (ax.yaxis, ax.get_ylabel())):
            if ax.axison and ("USD" in titulo or "CLP" in titulo):
                v0, v1 = sorted(eje.get_view_interval())
                out += [tl.get_text() for loc, tl in zip(eje.get_ticklocs(), eje.get_ticklabels())
                        if tl.get_visible() and "$" in tl.get_text() and v0 - 1e-9 <= loc <= v1 + 1e-9]
    return out


def textos_dibujados(fig) -> list:
    """Texto completo de todo lo que se ve en la figura: textos, títulos, leyendas y rótulos de ejes dibujados."""
    out = [t.get_text() for t in fig.texts]
    for ax in fig.axes:
        out += [t.get_text() for t in ax.texts] + [ax.get_title(), ax.get_xlabel(), ax.get_ylabel()]
        leg = ax.get_legend()
        if leg is not None:
            out += [t.get_text() for t in leg.get_texts()]
        if ax.axison:
            for eje in (ax.xaxis, ax.yaxis):
                v0, v1 = sorted(eje.get_view_interval())
                out += [tl.get_text() for loc, tl in zip(eje.get_ticklocs(), eje.get_ticklabels())
                        if tl.get_visible() and v0 - 1e-9 <= loc <= v1 + 1e-9]
    return [t for t in out if str(t).strip()]


def fuentes_en_texto(fig) -> set:
    textos = " ".join(t.get_text() for a in [fig] + fig.axes for t in a.texts)
    textos += " " + " ".join(a.get_title() + " " + a.get_xlabel() + " " + a.get_ylabel() + " " +
                             " ".join(tl.get_text() for tl in a.get_yticklabels()) for a in fig.axes)
    claves = {clave for clave, rx, _ in _FUENTES_DIAPO if re.search(rx, textos)}
    # Ronda 25 (B1): el Banco Central se cita donde se convierte moneda, con el mismo patrón del registro único
    if re.search(patron_bcch(), textos.lower()):
        claves.add("bcch")
    return claves


def _marcadores(fig, holgura_pt: float = 5.0) -> list:
    """Centro, semiancho y semialto (en píxeles, con una holgura) de cada marcador dibujado en los ejes de la figura (triángulos, cuadrados, círculos
    de las series). Regla de la versión 1.21.1: ninguna etiqueta puede quedar pegada a un marcador de otra serie (la
    etiqueta «$9.917 (N<30)» del gráfico 07 tocaba el triángulo de Empresas Grandes)."""
    fig.canvas.draw()
    out = []
    for ax in fig.axes:
        for ln in ax.get_lines():
            if not ln.get_visible() or ln.get_marker() in (None, "None", "", " ", ","):
                continue
            xs, ys = ln.get_xdata(), ln.get_ydata()
            if len(xs) == 0:
                continue
            k = fig.dpi / 72
            holgura = holgura_pt * k  # 5 pt de aire entre una etiqueta y cualquier marcador
            m, e = ln.get_marker(), ln.get_markeredgewidth()
            # semiancho y semialto reales del marcador: «|» y «_» son trazos finos (las tapas de las barras de error)
            if m == "|":
                hw, hh = e / 2 * k, (ln.get_markersize() / 2 + e / 2) * k
            elif m == "_":
                hw, hh = (ln.get_markersize() / 2 + e / 2) * k, e / 2 * k
            else:
                hw = hh = (ln.get_markersize() / 2 + e / 2) * k
            for px, py in ax.transData.transform(list(zip(xs, ys))):
                out.append((float(px), float(py), hw + holgura, hh + holgura, ax, m))
        # los puntos de dispersión (scatter) también son marcadores, con su radio real más 2 px de aire, el mismo que usa
        # colocar_etiquetas para las burbujas (segunda revisión independiente de la 1.21.1, #7: el manifiesto contaba 0
        # marcadores en los gráficos 02 y 04)
        for col in ax.collections:
            if not (isinstance(col, PathCollection) and col.get_visible()) or len(col.get_offsets()) == 0:
                continue
            tamanos = np.resize(np.asarray(col.get_sizes(), dtype=float), len(col.get_offsets()))
            centros = col.get_offset_transform().transform(np.asarray(col.get_offsets(), dtype=float))
            for (px, py), s_pt2 in zip(centros, tamanos):
                r = (s_pt2 ** 0.5) / 2 * fig.dpi / 72 + 2
                out.append((float(px), float(py), r, r, ax, "o"))
    return out


def verificar_sin_solapes(fig, nombre: str, margen: float = 1.0) -> None:
    """Regla inmutable (ronda 20): ningún texto de un gráfico o diapositiva puede montarse sobre otro (títulos de ejes,
    pies de fuente, rótulos, etiquetas, leyendas). Si ocurre, el pipeline se detiene antes de guardar."""
    cajas = _cajas_texto(fig)
    if nombre.endswith(".png") and fig._suptitle is not None:
        _bb = fig._suptitle.get_window_extent(fig.canvas.get_renderer())
        RECORTE_TITULO_PNG[nombre] = max(0.0, 1.0 - (_bb.y0 - 6) / fig.bbox.height)
    choques = []
    for i in range(len(cajas)):
        for j in range(i + 1, len(cajas)):
            (n1, t1, a), (n2, t2, b) = cajas[i], cajas[j]
            if n1 == n2 and n1.startswith("rótulos"):
                continue
            ancho = min(a.x1, b.x1) - max(a.x0, b.x0) - 2 * margen
            alto = min(a.y1, b.y1) - max(a.y0, b.y0) - 2 * margen
            if ancho > 0 and alto > 0:
                choques.append(f"{n1} «{t1}» se monta sobre {n2} «{t2}»")
    # ningún texto puede salirse del borde de la figura (regla R83, ronda 21: el subtítulo de og_image quedaba cortado)
    fb = fig.bbox
    for n1, t1, a in cajas:
        if n1 != "imagen incrustada" and (a.x0 < fb.x0 - 0.5 or a.x1 > fb.x1 + 0.5 or a.y0 < fb.y0 - 0.5 or a.y1 > fb.y1 + 0.5):
            choques.append(f"{n1} «{t1}» se sale del borde de la figura")
    # toda fuente que nombre la figura lleva su enlace en la misma figura (regla R84, ronda 21)
    todo = " ".join(t.get_text() for a in [fig] + fig.axes for t in a.texts)
    faltan = [c for c in fuentes_en_texto(fig) if URL_FUENTE[c].rstrip("/") not in todo]
    if faltan:
        choques.append("nombra la fuente sin su enlace: " + ", ".join(NOMBRE_FUENTE[c] for c in faltan))
    # ningún texto dentro de un panel queda encima o pegado a un marcador de una serie (versión 1.21.1)
    # Excepción única: el rótulo de un intervalo (gid «rotulo_ic») va a continuación de la tapa de su propia barra de
    # error, en la misma fila; cualquier otro marcador cuenta.
    marcas = _marcadores(fig)
    rend = fig.canvas.get_renderer()
    for ax in fig.axes:
        for t in ax.texts:
            if not t.get_visible() or not str(t.get_text()).strip():
                continue
            a = t.get_window_extent(rend)
            for px, py, hw, hh, ax_m, m in marcas:
                if ax_m is not ax:
                    continue
                if t.get_gid() == "rotulo_ic" and m == "|" and a.y0 <= py <= a.y1 and a.x0 - px >= hw:
                    continue  # va después de su propia tapa, separado al menos por su semiancho y la holgura
                if m in ("|", "_"):  # trazo fino: su rectángulo
                    toca = a.x0 < px + hw and a.x1 > px - hw and a.y0 < py + hh and a.y1 > py - hh
                else:  # marcador lleno: círculo de su radio más la holgura (el mismo que usa colocar_etiquetas)
                    cx, cy = min(max(px, a.x0), a.x1), min(max(py, a.y0), a.y1)
                    toca = (cx - px) ** 2 + (cy - py) ** 2 < max(hw, hh) ** 2
                if toca:
                    choques.append(f"texto del gráfico «{str(t.get_text())[:60]}» queda pegado a un marcador de una serie")
                    break
    geo = {"marcadores": len(marcas), "barras": 0, "segmentos_error": 0, "lineas_referencia": 0,
           "etiquetas_de_serie": 0, "choques": 0, "etiquetas_ambiguas": 0,
           "etiquetas_del_lado_de_su_valor": LADO_DE_SU_VALOR.get(nombre, 0)}
    for ax in fig.axes:
        choques_ax, ambiguas = _choques_con_barras_y_lineas(fig, ax, marcas, geo)
        choques.extend(choques_ax)
        geo["etiquetas_ambiguas"] += ambiguas
    geo["choques"] = len(choques)
    if choques:
        raise RuntimeError(f"{nombre}: textos superpuestos o incompletos: " + " | ".join(choques[:6]))
    TEXTOS_FIG[nombre] = textos_dibujados(fig)
    MARCAS_EJE[nombre] = marcas_de_eje(fig)
    GEOMETRIA_FIG[nombre] = geo


def _lineas_de_referencia(ax) -> list:
    """Extremos en píxeles de las líneas de referencia del panel (axvline/axhline: rectas sin marcador dibujadas en
    coordenadas mixtas de datos y del eje), como la meta del 20% o las medianas de referencia."""
    out = []
    for ln in ax.get_lines():
        xd, yd = np.asarray(ln.get_xdata(), dtype=float), np.asarray(ln.get_ydata(), dtype=float)
        if (ln.get_visible() and ln.get_marker() in (None, "None", "", " ", ",") and len(xd) == 2
                and ln.get_transform() != ax.transData and (xd[0] == xd[1] or yd[0] == yd[1])):
            out.append(ln.get_transform().transform(np.column_stack([xd, yd])))
    return out


LADO_DE_SU_VALOR = {}  # por PNG: etiquetas de barra que se comprobó que quedan del mismo lado de la meta que su valor


def _tapa_en_parte_una_barra(ax, caja, rend) -> bool:
    for b in (b.get_window_extent(rend) for b in ax.patches
              if isinstance(b, Rectangle) and b.get_visible() and b.get_width() != 0 and b.get_height() != 0):
        ancho = min(caja.x1, b.x1) - max(caja.x0, b.x0)
        alto = min(caja.y1, b.y1) - max(caja.y0, b.y0)
        dentro = caja.x0 >= b.x0 - 0.5 and caja.x1 <= b.x1 + 0.5 and caja.y0 >= b.y0 - 0.5 and caja.y1 <= b.y1 + 0.5
        if ancho > 0.5 and alto > 0.5 and not dentro:
            return True
    return False


AIRE_LINEA_PX = 8  # a 300 ppp, casi 2 pt: con medio píxel el rótulo de Oracle rozaba la meta (decisión D8)


def despejar_linea_vertical(fig, ax, t, x_linea: float, x_ancla: float, intentos, nombre: str) -> None:
    """La etiqueta de una barra queda entera del mismo lado de una línea de referencia vertical que el valor que
    rotula (x_ancla: el final de la barra o de su bigote). Prueba las ubicaciones de «intentos» en orden (cada una
    ajusta el texto) y toma la primera que no cruza la línea ni tapa en parte una barra. Sin ninguna, detiene el
    pipeline. Segunda revisión independiente de la 1.21.1, #5: «17,2%», «17,1%» y «6,8% (±4,3 pp)» se pasaban a la
    derecha de la meta del 20% y un valor bajo la meta se leía como si estuviera sobre ella."""
    rend = fig.canvas.get_renderer()
    for aplicar in intentos:
        aplicar(t)
        fig.canvas.draw()
        caja = _caja_con_recuadro(t, rend)
        linea_px = ax.transData.transform((x_linea, 0))[0]
        del_lado = caja.x1 < linea_px - AIRE_LINEA_PX if x_ancla < x_linea else caja.x0 > linea_px + AIRE_LINEA_PX
        if del_lado and not _tapa_en_parte_una_barra(ax, caja, rend):
            LADO_DE_SU_VALOR[nombre] = LADO_DE_SU_VALOR.get(nombre, 0) + 1
            return
    raise RuntimeError(f"{nombre}: la etiqueta «{t.get_text()}» no cabe del lado de la meta en que está su valor")


def _dentro_de_la_barra(val: float, y_centro: float, despeje: float):
    """Ubicación alternativa: texto blanco dentro de su barra, centrado en su alto y alineado a su final, con el mayor
    tamaño que cabe."""
    def aplicar(t, tam=[7.2]):
        t.set_bbox(None)
        t.set_position((val - despeje, y_centro))
        t.set_ha("right")
        t.set_color("white")
        t.set_fontsize(tam[0])
    return [lambda t, k=k: aplicar(t, [k]) for k in (7.2, 6.8, 6.4, 6.0)]


def _caja_con_recuadro(t, rend):
    """Caja del texto con su recuadro blanco (si lo tiene): el recuadro también tapa lo que hay debajo."""
    caja = t.get_window_extent(rend)
    parche = t.get_bbox_patch()
    if parche is not None and parche.get_visible() and parche.get_alpha() not in (0, 0.0):
        from matplotlib.transforms import Bbox
        caja = Bbox.union([caja, parche.get_window_extent(rend)])
    return caja


def _choques_con_barras_y_lineas(fig, ax, marcas, geo):
    """Revisión independiente de la 1.21.1 (#5 y #4): 1) ningún texto (con su recuadro) tapa en parte una barra: o
    queda fuera de ella o entera dentro; 2) ningún texto cruza un bigote de una barra de error (LineCollection) ni, en un panel
    de barras, una línea de referencia (axvline/axhline, como la meta del 20%); 3) una etiqueta de serie (colocar_etiquetas) queda más
    cerca de su propio punto que de cualquier marcador de otra serie, para que no se lea como el valor de otro."""
    rend = fig.canvas.get_renderer()
    barras = [b.get_window_extent(rend) for b in ax.patches
              if isinstance(b, Rectangle) and b.get_visible() and b.get_width() != 0 and b.get_height() != 0]
    segmentos = []
    for col in ax.collections:
        if isinstance(col, LineCollection) and col.get_visible():
            tr = col.get_transform()
            segmentos += [tr.transform(np.asarray(s)[[0, -1]]) for s in col.get_segments() if len(s) >= 2]
    # las líneas de referencia (axvline/axhline) cuentan en todos los paneles: en las barras, una etiqueta que cruza la
    # meta se lee como un valor sobre el umbral; en las dispersiones, el recuadro blanco de una etiqueta cortaba la
    # mediana punteada y la meta (segunda revisión independiente de la 1.21.1, #7)
    referencias = _lineas_de_referencia(ax)
    geo["barras"] += len(barras)
    geo["segmentos_error"] += len(segmentos)
    geo["lineas_referencia"] += len(referencias)
    choques, ambiguas = [], 0

    def _cruza(caja, extremos):
        (x0, y0), (x1, y1) = extremos
        return any(caja.x0 + 0.5 < x0 + (x1 - x0) * k / 40 < caja.x1 - 0.5 and caja.y0 + 0.5 < y0 + (y1 - y0) * k / 40 < caja.y1 - 0.5
                   for k in range(41))

    def _dist(caja, px, py):
        cx, cy = min(max(px, caja.x0), caja.x1), min(max(py, caja.y0), caja.y1)
        return ((cx - px) ** 2 + (cy - py) ** 2) ** 0.5

    for t in ax.texts:
        if not t.get_visible() or not str(t.get_text()).strip():
            continue
        caja, txt = _caja_con_recuadro(t, rend), str(t.get_text())[:60]
        for b in barras:
            ancho = min(caja.x1, b.x1) - max(caja.x0, b.x0)
            alto = min(caja.y1, b.y1) - max(caja.y0, b.y0)
            dentro = caja.x0 >= b.x0 - 0.5 and caja.x1 <= b.x1 + 0.5 and caja.y0 >= b.y0 - 0.5 and caja.y1 <= b.y1 + 0.5
            if ancho > 0.5 and alto > 0.5 and not dentro:
                choques.append(f"texto del gráfico «{txt}» tapa en parte una barra")
                break
        if any(_cruza(caja, s) for s in segmentos):
            choques.append(f"texto del gráfico «{txt}» cruza el bigote de una barra de error")
        if any(_cruza(caja, r) for r in referencias):
            choques.append(f"texto del gráfico «{txt}» cruza una línea de referencia")
        propio = getattr(t, "punto_propio", None)
        if t.get_gid() == "etiqueta_serie":
            geo["etiquetas_de_serie"] += 1
        if t.get_gid() == "etiqueta_serie" and propio is not None and not getattr(t, "con_linea_guia", False):
            px, py = ax.transData.transform(propio)
            d_propio = _dist(caja, px, py)
            for qx, qy, _, _, ax_m, _ in marcas:
                if ax_m is ax and (qx - px) ** 2 + (qy - py) ** 2 > 4 and _dist(caja, qx, qy) <= d_propio:
                    choques.append(f"la etiqueta «{txt}» queda más cerca de un marcador de otra serie que de su punto")
                    ambiguas += 1
                    break
    return choques, ambiguas


def burbujas_superpuestas(paneles) -> str:
    """Grupos de tecnologías con casi la misma posición (≤ 0,5 pp en el eje X y ≤ 5% en la mediana): sus burbujas se
    superponen; el pie lo dice una vez por grupo, con los valores, y el centro de cada una lleva un punto (regla R85)."""
    frases = []
    for df, xcol, panel in paneles:
        filas = list(df[["tecnologia", xcol, "mediana_usd"]].itertuples(index=False))
        grupo = list(range(len(filas)))
        def raiz(k):
            while grupo[k] != k:
                k = grupo[k]
            return k
        for a in range(len(filas)):
            for b in range(a + 1, len(filas)):
                (_, x1, y1), (_, x2, y2) = filas[a], filas[b]
                if abs(x1 - x2) <= 0.5 and abs(y1 - y2) <= 0.05 * max(y1, y2):
                    grupo[raiz(b)] = raiz(a)
        comps = {}
        for k in range(len(filas)):
            comps.setdefault(raiz(k), []).append(k)
        for miembros in comps.values():
            if len(miembros) > 1:
                nombres = [f"{filas[k][0]} ({fmt_es_pct(filas[k][1], 2)})" for k in miembros]
                lista = ", ".join(nombres[:-1]) + " y " + nombres[-1]
                frases.append(f"Panel {panel}: {lista} se superponen (el punto marca el centro de cada burbuja).")
    return (" " + " ".join(frases)) if frases else ""


def colocar_etiquetas(fig, ax, puntos, textos, tam_burbuja, obstaculos=(), lineas=(), estilo=None) -> None:
    """Ubica cada etiqueta sin tapar otras etiquetas, burbujas, la leyenda ni los textos de referencia, y dentro del
    panel. Prueba posiciones alrededor de cada burbuja (8 direcciones, distancia creciente) y toma la primera libre; si
    queda lejos de su burbuja dibuja una línea guía. Si no hay lugar, detiene el pipeline: nunca se publica un gráfico
    con etiquetas superpuestas ni con posiciones tecleadas a mano."""
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    caja_ax = ax.get_window_extent(rend)
    ocupadas = [o.get_window_extent(rend).expanded(1.05, 1.15) for o in obstaculos]
    burbujas = []
    for (x, y), s in zip(puntos, tam_burbuja):
        px, py = ax.transData.transform((x, y))
        burbujas.append((px, py, (s ** 0.5) / 2 * fig.dpi / 72 + 2))
    # las líneas de las series también son obstáculos: se muestrean como puntos de 3 px
    for xs, ys in lineas:
        pts = ax.transData.transform(list(zip(xs, ys)))
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            for k in range(31):
                burbujas.append((x0 + (x1 - x0) * k / 30, y0 + (y1 - y0) * k / 30, 3.0))
    estilo = estilo or dict(fontsize=7.6, fontweight="bold", color=GRAY_DARK)
    n_pts = len(puntos)
    # los marcadores de todas las series también son obstáculos, con su tamaño real más una holgura (versión 1.21.1)
    marcas = [(px, py, max(hw, hh)) for px, py, hw, hh, ax_m, _ in _marcadores(fig) if ax_m is ax]
    burbujas.extend(marcas)
    # las líneas de referencia del panel (meta, medianas) también son obstáculos: se muestrean cada 3 px
    for (x0, y0), (x1, y1) in _lineas_de_referencia(ax):
        pasos = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) / 3))
        burbujas.extend((x0 + (x1 - x0) * k / pasos, y0 + (y1 - y0) * k / pasos, 2.5) for k in range(pasos + 1))
    # marcadores de OTRAS series: los que no coinciden con ninguno de los puntos que se rotulan (revisión de la 1.21.1,
    # #5: la etiqueta «$9.917 (N<30)» se leía como el valor del triángulo de Empresas Grandes 2020)
    propios = [ax.transData.transform(pt) for pt in puntos]
    ajenos = [(qx, qy, r) for qx, qy, r in marcas if all((qx - ox) ** 2 + (qy - oy) ** 2 > 4 for ox, oy in propios)]
    # burbujas que se superponen entre sí (centros más cerca que el radio mayor): se declaran en el pie del gráfico
    pegadas = {i: {j for j in range(n_pts) if j != i and (burbujas[i][0] - burbujas[j][0]) ** 2 + (burbujas[i][1] - burbujas[j][1]) ** 2
                   < max(burbujas[i][2], burbujas[j][2]) ** 2} for i in range(n_pts)}

    # en las burbujas superpuestas se marca el centro exacto con un punto: la línea guía termina en ese punto
    for i in range(n_pts):
        if pegadas[i]:
            ax.scatter([puntos[i][0]], [puntos[i][1]], s=7, color=GRAY_DARK, zorder=7, linewidths=0)

    def _dist_caja(b, px, py):
        cx, cy = min(max(px, b.x0), b.x1), min(max(py, b.y0), b.y1)
        return ((cx - px) ** 2 + (cy - py) ** 2) ** 0.5

    def ambigua(b, i, con_linea):
        """Regla R85 (ronda 21): una etiqueta nunca puede parecer de la burbuja vecina. Sin línea guía, su burbuja debe
        ser la más cercana; con línea guía, la línea no puede cruzar otra burbuja; y frente a una burbuja superpuesta a la
        suya, la etiqueta siempre queda del lado de su propia burbuja."""
        px, py, r = burbujas[i]
        propia = _dist_caja(b, px, py) - r
        lx, ly = min(max(px, b.x0), b.x1), min(max(py, b.y0), b.y1)
        # sin línea guía, frente a una burbuja superpuesta la etiqueta queda del lado de la suya; con línea guía, la línea
        # termina en el punto que marca el centro de su burbuja y eso basta
        for j in (pegadas[i] if not con_linea else ()):
            qx, qy, rj = burbujas[j]
            if _dist_caja(b, qx, qy) < _dist_caja(b, px, py) - 1:
                return True
        for j in range(n_pts):
            if j == i or j in pegadas[i]:
                continue
            qx, qy, rj = burbujas[j]
            if not con_linea and _dist_caja(b, qx, qy) - rj <= propia:
                return True
            if not con_linea:
                continue
            dx, dy = px - lx, py - ly
            L2 = dx * dx + dy * dy
            if L2 > 0:
                u = max(0.0, min(1.0, ((qx - lx) * dx + (qy - ly) * dy) / L2))
                if (lx + u * dx - qx) ** 2 + (ly + u * dy - qy) ** 2 < rj ** 2:
                    return True
        # la etiqueta queda más cerca de su punto que de cualquier marcador de otra serie: sin línea guía, contando el
        # tamaño de cada marcador; con línea guía, su extremo más cerca del punto que del centro de cualquier otro
        if con_linea:
            return any(_dist_caja(b, qx, qy) <= _dist_caja(b, px, py) for qx, qy, _ in ajenos)
        return any(_dist_caja(b, qx, qy) - rj <= propia for qx, qy, rj in ajenos)

    def choca(b):
        if b.x0 < caja_ax.x0 + 2 or b.x1 > caja_ax.x1 - 2 or b.y0 < caja_ax.y0 + 2 or b.y1 > caja_ax.y1 - 2:
            return True
        if any(b.overlaps(o) for o in ocupadas):
            return True
        for px, py, r in burbujas:
            cx, cy = min(max(px, b.x0), b.x1), min(max(py, b.y0), b.y1)
            if (cx - px) ** 2 + (cy - py) ** 2 < r ** 2:
                return True
        return False

    direcciones = [(1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)]
    lineas_guia = []
    DIRECCIONES_INTERMEDIAS = [(1, 0.5), (0.5, 1), (1, -0.5), (0.5, -1), (-1, 0.5), (-0.5, 1), (-1, -0.5), (-0.5, -1)]
    PASOS_SIN_LINEA = 4  # hasta 18 px (4 pt) de su burbuja la etiqueta va sin línea guía

    def _ubicar(i, pasos) -> bool:
        # la etiqueta tal cual y, si su nombre tiene espacios, una variante más angosta con el nombre en dos líneas
        nombre, _, resto = textos[i].partition("\n")
        variantes = [textos[i]] + ([nombre.replace(" ", "\n", 1) + "\n" + resto] if " " in nombre and resto else [])
        return any(_ubicar_texto(i, txt, pasos) for txt in variantes)

    def _ubicar_texto(i, txt, pasos) -> bool:
        (x, y), (px, py, r) = puntos[i], burbujas[i]
        # con línea guía también prueba 8 direcciones intermedias (la línea de Google Cloud cruzaba la etiqueta de
        # TypeScript en las 8 principales)
        dirs = direcciones if pasos[0] < PASOS_SIN_LINEA else direcciones + DIRECCIONES_INTERMEDIAS
        for paso in pasos:
            dist = r * 0.7 + 3 + paso * 6
            for dx, dy in dirs:
                ha = "left" if dx > 0 else ("right" if dx < 0 else "center")
                va = "bottom" if dy > 0 else ("top" if dy < 0 else "center")
                tx, ty = ax.transData.inverted().transform((px + dx * dist, py + dy * dist))
                t = ax.text(tx, ty, txt, ha=ha, va=va, zorder=6, **estilo,
                            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.9))
                b = t.get_window_extent(rend).expanded(1.04, 1.08)
                ax_px, ay_px = px + dx * dist, py + dy * dist
                tramo = [(ax_px + (px - ax_px) * k / 40, ay_px + (py - ay_px) * k / 40) for k in range(41)] if paso > PASOS_SIN_LINEA - 1 else []
                # la línea guía no puede cruzar otra etiqueta (regla R85: la línea de Azure pasaba bajo la etiqueta de
                # Google Cloud y parecía ser suya), y la etiqueta no puede quedar sobre una línea ya dibujada
                cruza = any(o.contains(qx, qy) for o in ocupadas for qx, qy in tramo[1:-1])
                sobre_linea = any(b.contains(qx, qy) for qx, qy in lineas_guia)
                if choca(b) or ambigua(b, i, paso > PASOS_SIN_LINEA - 1) or cruza or sobre_linea:
                    t.remove()
                    continue
                creados.append(t)
                t.set_gid("etiqueta_serie")
                t.punto_propio = (x, y)  # verificar_sin_solapes comprueba que nadie más quede más cerca
                t.con_linea_guia = paso > PASOS_SIN_LINEA - 1
                ocupadas.append(b)
                lineas_guia.extend(tramo)
                if paso > PASOS_SIN_LINEA - 1:
                    creados.append(ax.annotate("", xy=(x, y), xytext=(tx, ty), zorder=5,
                                               arrowprops=dict(arrowstyle="-", color=GRAY_MID, lw=0.7)))
                return True
        return False

    # dos rondas: primero las etiquetas que caben junto a su burbuja (sin línea guía) y después, con línea guía, las
    # demás; así una etiqueta con línea guía no le quita a otra su único lugar junto a su burbuja (segunda revisión
    # independiente de la 1.21.1, #7: con la meta y la mediana como obstáculos, Azure se quedaba sin lugar)
    # si una etiqueta no encuentra lugar, se borran las del panel y se reintenta con ella al frente (hasta una vez por
    # etiqueta): el orden por tamaño de burbuja dejaba a MongoDB sin lugar por la etiqueta de Microsoft SQL Server
    orden = sorted(range(len(textos)), key=lambda i: -tam_burbuja[i])
    base_ocupadas = list(ocupadas)
    creados = []
    for _ in range(len(textos) + 1):
        pendientes = [i for i in orden if not _ubicar(i, range(PASOS_SIN_LINEA))]
        fallida = next((i for i in pendientes if not _ubicar(i, range(PASOS_SIN_LINEA, 90))), None)
        if fallida is None:
            return
        for art in creados:
            art.remove()
        creados.clear()
        ocupadas[:] = base_ocupadas
        lineas_guia.clear()
        orden = [fallida] + [i for i in orden if i != fallida]
    raise RuntimeError(f"No hay lugar libre para la etiqueta «{textos[orden[0]].splitlines()[0]}» en el gráfico")


# =============================================================================
# VISUAL 1: DEMANDA VS ADOPCIÓN
# =============================================================================
def fig_01_demanda_vs_adopcion() -> Path:
    """Visual 1 (P1): Barras horizontales agrupadas + línea meta 20% (Curso 6, pág. 1)."""
    p1_csv = pd.read_csv(RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv")
    
    rows = []
    for tipo in ["Lenguaje", "Base de datos", "Cloud"]:
        sub = p1_csv[p1_csv["tipo_tecnologia"] == tipo].sort_values("pct_demanda_gob_total", ascending=False).head(4)
        for _, item in sub.iterrows():
            rows.append(
                {
                    "label": f"{item['tecnologia']}  [{tipo[:3].upper()}]",
                    "gob": pct_exacto(item, "gob_n_ofertas"),
                    "so_cl": pct_exacto(item, "so_n_chile"),
                    "so_lat": pct_exacto(item, "so_n_latam"),
                    "inf_cl": item["ic95_wilson_inf_pct_chile"],
                    "sup_cl": item["ic95_wilson_sup_pct_chile"],
                }
            )
    df = pd.DataFrame(rows).iloc[::-1].reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(11.8, 7.2), dpi=300)
    y = np.arange(len(df))
    h = 0.25

    ax.barh(y + h, df["gob"], height=h, color=NAVY, label=f"Demanda Ofertas GOB 2026 (N={CIFRAS['gob_total_scope']['str']})", zorder=3)
    ax.barh(y, df["so_cl"], height=h, color=TEAL, label=f"Uso declarado Chile SO 2024 (N={CIFRAS['so_chile_total']['str']}, IC 95% de Wilson)", zorder=3, xerr=[df["so_cl"] - df["inf_cl"], df["sup_cl"] - df["so_cl"]], capsize=0, error_kw=dict(ecolor="#004D36", lw=1.2, capthick=1.2))
    ax.barh(y - h, df["so_lat"], height=h, color=AMBER, alpha=0.9, label=f"Uso declarado LatAm SO 2024 (N={CIFRAS['so_latam_total']['str']})", zorder=3)

    ax.axvline(META_PCT, color=ORANGE, linestyle="--", linewidth=1.6, zorder=4)
    ax.text(20.7, len(df) - 0.25, f"Meta ≥ {META_STR} (Obj. Métrico #1)", color=ORANGE_TEXTO, fontsize=9, fontweight="bold")

    por_despejar = []  # etiquetas que se apartan de la meta una vez fijada la escala del eje
    for i, val in enumerate(df["gob"]):
        t_gob = ax.text(
            val + DESPEJE_PCT,
            i + h + 0.05,  # sobre la mitad alta de su barra: no toca la tapa de la barra de error de Chile (v1.21.1)
            fmt_es_pct(val, 1),
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color=NAVY,
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.92),
        )
        por_despejar.append((t_gob, val, [lambda t: None] + _dentro_de_la_barra(val, i + h, DESPEJE_PCT)))
    for i, (val, inf, sup) in enumerate(zip(df["so_cl"], df["inf_cl"], df["sup_cl"])):
        # a la derecha del bigote y también del final de la barra de LatAm de su fila, que queda justo debajo
        x_libre = max(sup, df["so_lat"].iloc[i])
        t_cl = ax.text(
            x_libre + DESPEJE_PCT,
            i - 0.01,
            f"{fmt_es_pct(val, 1)} [{fmt_es_num(inf, 1)}–{fmt_es_num(sup, 1)}]",
            va="center",
            fontsize=7.3,
            color="#006B4E",
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.92),
        )
        x_bigote = sup

        def _tras_el_bigote(t, tam, corto, x=x_bigote, v=val, a=inf, b=sup, fila=i):
            # sin recuadro y centrada en su fila, su alto cabe en el de la barra de Chile y no tapa la barra de LatAm de
            # abajo; en su forma corta omite los decimales del intervalo de Wilson, que dice la leyenda
            t.set_bbox(None)
            t.set_position((x + DESPEJE_PCT, fila))
            t.set_fontsize(tam)
            if corto:
                t.set_text(f"{fmt_es_pct(v, 1)} [{fmt_es_num(a, 0)}–{fmt_es_num(b, 0)}]")
        por_despejar.append((t_cl, x_bigote, [lambda t: None] + [lambda t, k=k, c=c, f=_tras_el_bigote: f(t, k, c)
                                                                  for c in (False, True) for k in (7.3, 6.8, 6.4, 6.0)]))

    ax.set_yticks(y)
    ax.set_yticklabels(df["label"], fontsize=8.8, fontweight="bold", color=GRAY_DARK)
    # el eje sale de los datos (barras, barras de error y etiquetas): un límite fijo recortaba JavaScript LatAm
    ax.set_xlim(0, float(max(df["gob"].max(), df["so_lat"].max(), df["sup_cl"].max())) * 1.22)
    ax.xaxis.set_major_formatter(FuncFormatter(axis_fmt_pct))
    ax.set_xlabel("% de Ofertas (Get on Board 2026) / % de Desarrolladores (Stack Overflow 2024)", fontsize=9.2)
    estilizar_ejes(ax, "x")

    fig.suptitle(
        f"Solo {N_TOP_META} Tecnologías Superan el {META_STR} de Demanda en Ofertas GOB: {LISTA_TOP_META}",
        fontsize=11.6,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    fig.text(
        0.02,
        0.932,
        "Top 4 por categoría • Demanda en Get on Board (2026) vs. Adopción en Stack Overflow (2024) • Barras de error: IC 95% de Wilson (Chile)",
        fontsize=9.0,
        color=GRAY_MID,
        ha="left",
    )
    ax.legend(loc="lower right", frameon=False, fontsize=8.8)
    pie_fuente(fig, f"Fuente: Get on Board API v0 (01-ene a 10-nov-2026, zona America/Santiago, N={CIFRAS['gob_total_scope']['str']}) y Stack Overflow Survey 2024 (Chile N={CIFRAS['so_chile_total']['str']}; LatAm 19 países N={CIFRAS['so_latam_total']['str']}). Poblaciones separadas.", gob=True, so=True)
    ajustar_con_pie(fig, 0.92)
    # con la disposición final de la figura (el pie y la leyenda mueven los ejes)
    for t_et, x_ancla, intentos in por_despejar:
        despejar_linea_vertical(fig, ax, t_et, META_PCT, x_ancla, intentos, "01_demanda_vs_adopcion_p1.png")
    out = VIZ_DIR / "01_demanda_vs_adopcion_p1.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 2: MATRIZ VOLUMEN VS SALARIO (Q11)
# =============================================================================
def fig_02_matriz_volumen_vs_salario() -> Path:
    """Visual 2 (Q11): Dispersión / burbujas por cuadrantes Demanda/Uso % vs Mediana USD (Curso 6, pág. 3)."""
    q11_csv = pd.read_csv(RES_DIR / "resumen_q11_tecnologia_vs_salario.csv")
    gob = q11_csv[q11_csv["fuente"] == "Get on Board 2026"].copy()
    so = q11_csv[q11_csv["fuente"] == "Stack Overflow LatAm 2024"].copy()

    cat_colors = {"Lenguaje": BLUE, "Cloud": ORANGE, "Base de datos": TEAL}
    fig, axes = plt.subplots(1, 2, figsize=(12.8, 7.2), dpi=300)

    med_gob_ref = float(CIFRAS["q11_mediana_referencia_gob"]["val"])  # publicada en cifras_oficiales (regla R98)
    med_so_ref = float(CIFRAS["q11_mediana_referencia_so"]["val"])

    # Panel A: Get on Board 2026
    ax = axes[0]
    # Burbujas semitransparentes y de mayor a menor tamaño: ninguna queda tapada por otra más grande
    _orden = gob.sort_values("n", ascending=False, kind="stable")
    ax.scatter(_orden["pct_demanda_gob_total"], _orden["mediana_usd"], s=_orden["n"] * 4.5,
               color=[cat_colors[c] for c in _orden["tipo_tecnologia"]], alpha=0.6,
               edgecolors="white", linewidth=1.2, zorder=4)
    for cat in sorted(gob["tipo_tecnologia"].unique()):
        ax.scatter([], [], s=60, color=cat_colors[cat], alpha=0.6, edgecolors="white", label=cat)
    ax.axvline(20.0, color=GRAY_MID, linestyle="--", linewidth=1.1, zorder=2)
    ax.axhline(med_gob_ref, color=GRAY_MID, linestyle="--", linewidth=1.1, zorder=2)
    _xa = gob["pct_demanda_gob_total"]
    ax.set_xlim(max(0.0, float(_xa.min()) - 6), float(_xa.max()) + 6)
    ax.set_ylim(0, float(gob["mediana_usd"].max()) * 1.4)
    ref_a = [ax.text(20.5, ax.get_ylim()[1] * 0.97, f"Meta ≥ {META_STR}", color=GRAY_MID, fontsize=7.8, va="top")]
    ax.plot([], [], linestyle="--", color=GRAY_MID, linewidth=1.1, label=f"Mediana de estas tecnologías: {dinero(med_gob_ref)} USD")
    ax.xaxis.set_major_formatter(FuncFormatter(axis_fmt_pct))
    ax.yaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax.set_title(f"A. Ofertas Get on Board 2026 (N ≥ 30 por tecnología)", fontsize=10.3, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel(f"% Demanda en Ofertas (N={CIFRAS['gob_total_scope']['str']})", fontsize=9)
    ax.set_ylabel("Mediana Salarial Mensual (USD)", fontsize=9)
    estilizar_ejes(ax, "both")
    ax.legend(loc="lower left", frameon=True, facecolor="white", edgecolor=GRAY_LIGHT, fontsize=8.2, markerscale=0.75)

    # Panel B: Stack Overflow LatAm 2024
    ax2 = axes[1]
    # Burbujas semitransparentes y de mayor a menor tamaño: ninguna queda tapada por otra más grande
    _orden = so.sort_values("n", ascending=False, kind="stable")
    ax2.scatter(_orden["pct_adopcion_latam"], _orden["mediana_usd"], s=_orden["n"] * 0.45,
               color=[cat_colors[c] for c in _orden["tipo_tecnologia"]], alpha=0.6,
               edgecolors="white", linewidth=1.2, zorder=4)
    for cat in sorted(so["tipo_tecnologia"].unique()):
        ax2.scatter([], [], s=60, color=cat_colors[cat], alpha=0.6, edgecolors="white", label=cat)
    ax2.axhline(med_so_ref, color=GRAY_MID, linestyle="--", linewidth=1.1, zorder=2)
    ref_pct = 40.0  # línea guía visual del gráfico, no es un dato
    ax2.axvline(ref_pct, color=GRAY_MID, linestyle="--", linewidth=1.1, zorder=2)
    _xb = so["pct_adopcion_latam"]
    ax2.set_xlim(max(0.0, float(_xb.min()) - 8), float(_xb.max()) + 8)
    ax2.set_ylim(0, float(so["mediana_usd"].max()) * 1.4)
    ref_b = [ax2.text(ref_pct + 0.5, ax2.get_ylim()[1] * 0.97, f"Referencia {numero(ref_pct, 0)}%", color=GRAY_MID, fontsize=7.8, va="top")]
    ax2.plot([], [], linestyle="--", color=GRAY_MID, linewidth=1.1, label=f"Mediana de estas tecnologías: {dinero(med_so_ref)} USD")
    ax2.xaxis.set_major_formatter(FuncFormatter(axis_fmt_pct))
    ax2.yaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax2.set_title(f"B. Profesionales SO LatAm 2024 (N ≥ 30 por tecnología)", fontsize=10.3, fontweight="bold", color=NAVY, loc="left")
    ax2.set_xlabel(f"% Adopción en LatAm (N={CIFRAS['so_latam_total']['str']})", fontsize=9)
    ax2.set_ylabel("Mediana Salarial Mensual (USD)", fontsize=9)
    estilizar_ejes(ax2, "both")
    ax2.legend(loc="lower left", frameon=True, facecolor="white", edgecolor=GRAY_LIGHT, fontsize=8.2, markerscale=0.75)

    fig.suptitle(
        "Cloud: medianas más altas en las ofertas, pero sin diferencia concluyente dentro de Senior + Lead",
        fontsize=12.0,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    nota_sup = burbujas_superpuestas([(gob, "pct_demanda_gob_total", "A"), (so, "pct_adopcion_latam", "B")])
    pie_fuente(fig, "Tamaño de burbuja proporcional a N de salarios válidos (Q11A/B). Regla N ≥ 30 cumplida en todos los puntos. Líneas punteadas indican medianas calculadas de referencia." + nota_sup, gob=True, so=True)
    ajustar_con_pie(fig, 0.91)
    leg_a, leg_b = ax.get_legend(), ax2.get_legend()
    colocar_etiquetas(fig, ax, list(zip(gob["pct_demanda_gob_total"], gob["mediana_usd"])),
                      [f"{t} (N={int(n)})\n{dinero(m)} USD" for t, m, n in zip(gob["tecnologia"], gob["mediana_usd"], gob["n"])],
                      list(gob["n"] * 4.5), obstaculos=ref_a + [leg_a])
    colocar_etiquetas(fig, ax2, list(zip(so["pct_adopcion_latam"], so["mediana_usd"])),
                      [f"{t} (N={int(n)})\n{dinero(m)} USD" for t, m, n in zip(so["tecnologia"], so["mediana_usd"], so["n"])],
                      list(so["n"] * 0.45), obstaculos=ref_b + [leg_b])
    out = VIZ_DIR / "02_matriz_volumen_vs_salario_q11.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 3: MAPA DE CALOR POR MERCADO (P1)
# =============================================================================
def fig_03_mapa_calor_tecnologias() -> Path:
    """Visual 3 (P1): Mapa de calor comparativo por mercado (Curso 6, pág. 5)."""
    p1_csv = pd.read_csv(RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv")
    rows = []
    for tipo in ["Lenguaje", "Base de datos", "Cloud"]:
        sub = p1_csv[p1_csv["tipo_tecnologia"] == tipo].sort_values("pct_demanda_gob_total", ascending=False).head(5)
        # Cada % sale del conteo y su denominador (redondeo único): los % del CSV ya vienen redondeados a 2 decimales
        # y volver a redondearlos a 1 daba 18,4% donde los documentos dicen 18,3% (51/278 = 18,345%).
        def _pct(n_col: str, den: str) -> float:
            n = item[n_col]
            return float("nan") if pd.isna(n) else 100.0 * float(n) / float(CIFRAS[den]["val"])
        for _, item in sub.iterrows():
            rows.append(
                {
                    "Tech": f"{item['tecnologia']} ({tipo[:3]})",
                    f"GOB Total\n(N={CIFRAS['gob_total_scope']['str']})": _pct("gob_n_ofertas", "gob_total_scope"),
                    f"GOB Chile\nLocal (N={CIFRAS['gob_chile_local_total']['str']})": _pct("n_gob_chile_local", "gob_chile_local_total"),
                    f"GOB Remoto\nsin país (N={CIFRAS['gob_remoto_sin_pais_total']['str']})": _pct("n_gob_remoto", "gob_remoto_sin_pais_total"),
                    f"SO Chile\n(N={CIFRAS['so_chile_total']['str']})": _pct("so_n_chile", "so_chile_total"),
                    f"SO LatAm\n(N={CIFRAS['so_latam_total']['str']})": _pct("so_n_latam", "so_latam_total"),
                }
            )
    df = pd.DataFrame(rows).set_index("Tech")

    fig, ax = plt.subplots(figsize=(11.0, 7.0), dpi=300)
    im = ax.imshow(df.values, cmap="YlGnBu", aspect="auto", vmin=0, vmax=70)

    ax.set_xticks(np.arange(df.shape[1]))
    ax.set_xticklabels(df.columns, fontsize=9, fontweight="bold", color=NAVY)
    ax.set_yticks(np.arange(df.shape[0]))
    ax.set_yticklabels(df.index, fontsize=8.8, color=GRAY_DARK)

    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            val = df.values[i, j]
            if pd.isna(val):  # celda con 1 a 4 ofertas (o su complemento): no se publica
                ax.text(j, i, "no publicado", ha="center", va="center", color=GRAY_MID, fontsize=7.6, style="italic")
                continue
            txt_color = "white" if val >= 36 else GRAY_DARK
            ax.text(j, i, f"{fmt_es_num(val, 1)}%", ha="center", va="center", color=txt_color, fontsize=8.3, fontweight="bold")

    ax.axhline(4.5, color="white", linewidth=2.5)
    ax.axhline(9.5, color="white", linewidth=2.5)

    cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.03)
    cbar.set_label("% de presencia", fontsize=8.8, color=GRAY_DARK)
    cbar.formatter = FuncFormatter(axis_fmt_pct)
    cbar.update_ticks()

    fig.suptitle(
        f"En vacantes remotas sin país declarado destacan AWS ({CIFRAS['gob_aws_remoto_pct']['str']}) y SQL ({CIFRAS['gob_sql_remoto_pct']['str']}), mientras en Chile Local predomina SQL ({CIFRAS['gob_sql_chile_pct']['str']})",
        fontsize=10.6,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    pie_fuente(fig, "Mapa de calor (Curso 6, pág. 5). Poblaciones independientes sin suma conjunta: columnas GOB miden vacantes 2026 y columnas SO miden uso declarado en 2024. «no publicado»: celda de 1 a 4 ofertas, o la que permitiría deducirla restando del total.", gob=True, so=True)
    ajustar_con_pie(fig, 0.93)
    out = VIZ_DIR / "03_mapa_calor_tecnologias_mercado.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 4: BANDAS EXPERIENCIA (P2)
# =============================================================================
def fig_04_bandas_experiencia() -> Path:
    """Visual 4 (P2): Bandas p25–p75 y mediana por experiencia con control N ≥ 30 (Curso 6, pág. 5)."""
    p2_csv = pd.read_csv(RES_DIR / "resumen_p2_salarios_experiencia.csv")
    gob_df = p2_csv[p2_csv["fuente"] == "Get on Board 2026 (Chile + remotas)"].set_index("seniority_nivel")
    so_df = p2_csv[p2_csv["fuente"] == "Stack Overflow LatAm 2024"].set_index("tramo_experiencia")

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.4), dpi=300)

    # Panel A: Get on Board (niveles agrupados según política de publicación)
    ax = axes[0]
    gob_order = [(RESTO, True), (SENIOR_LEAD, True)]
    for idx, (seg, valid) in enumerate(gob_order):
        if seg in gob_df.index:
            r = gob_df.loc[seg]
            c_bar = BLUE
            c_dot = ORANGE
            ax.barh(idx, r["p75_usd"] - r["p25_usd"], left=r["p25_usd"], height=0.45, color=c_bar, alpha=0.35, edgecolor=c_bar, linewidth=1.3, zorder=3)
            ax.scatter([r["mediana_usd"]], [idx], color=c_dot, s=90, zorder=5)
            tag = f"N={int(r['n'])}"
            ax.text(r["p75_usd"] + 85, idx, f"Med: {dinero(r['mediana_usd'])} USD\n({tag})", va="center", fontsize=8.3, color=NAVY, fontweight="bold")
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Junior + Trainee +\nSemi-Senior", "Senior + Lead"], fontsize=9.0, fontweight="bold", color=GRAY_DARK)
    ax.set_xlim(0, ax.dataLim.x1 * 1.25)  # el eje sale de los datos (barras y etiquetas)
    ax.xaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax.set_title(f"A. Get on Board 2026 (Chile Local + remotas): {CIFRAS['pub_tot_salto_pct']['str']} a Senior + Lead", fontsize=10, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel("Salario Mensual USD (Barra = p25–p75 | Punto = Mediana)", fontsize=8.8)
    estilizar_ejes(ax, "x")

    # Panel B: Stack Overflow LatAm
    ax2 = axes[1]
    so_order = ["0-1 años (<2)", "2-4 años", "5-9 años", "10+ años"]
    cl_med = float(CIFRAS["so_chile_salario_mediano"]["val"])
    ax2.axvline(cl_med, color=ORANGE, linestyle="--", linewidth=1.5, zorder=4)
    por_despejar = []
    for idx, seg in enumerate(so_order):
        r = so_df.loc[seg]
        ax2.barh(idx, r["p75_usd"] - r["p25_usd"], left=r["p25_usd"], height=0.48, color=TEAL, alpha=0.32, edgecolor=TEAL, linewidth=1.3, zorder=3)
        ax2.scatter([r["mediana_usd"]], [idx], color=NAVY, s=90, zorder=5)
        t_med = ax2.text(
            r["p75_usd"] + DESPEJE_USD,
            idx,
            f"Med: {dinero(r['mediana_usd'])} USD\n(N={r['n']})",
            va="center",
            fontsize=8.2,
            color=NAVY,
            fontweight="bold",
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.92),
        )
        def _sobre_la_banda(t, tam, med=r["mediana_usd"], fila=idx, n=r["n"]):
            # en una línea, centrada sobre su mediana y en el espacio libre encima de su banda
            t.set_text(f"Med: {dinero(med)} USD (N={n})")
            t.set_position((ax2.get_xlim()[1] * 0.012, fila + 0.27))  # desde el borde del panel: centrado cruzaba el eje
            t.set_ha("left")
            t.set_va("bottom")
            t.set_bbox(None)
            t.set_fontsize(tam)
        por_despejar.append((t_med, r["p75_usd"], [lambda t: None] + [lambda t, k=k, f=_sobre_la_banda: f(t, k) for k in (8.2, 7.6)]))

    # el rótulo de la mediana de Chile va en el espacio libre entre las dos primeras filas, sin tocar ninguna barra
    ax2.text(cl_med + DESPEJE_USD, 0.5, va="center", s=f"Mediana Chile SO\n{dinero(cl_med)} USD (N={CIFRAS['so_chile_salarios_validos']['str']})", color=ORANGE_TEXTO, fontsize=8.3, fontweight="bold", zorder=6, bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.92))
    ax2.set_yticks(range(4))
    ax2.set_yticklabels(so_order, fontsize=9.2, fontweight="bold", color=GRAY_DARK)
    ax2.set_xlim(0, ax2.dataLim.x1 * 1.22)
    ax2.xaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax2.set_title(f"B. Stack Overflow LatAm 2024 ({CIFRAS['so_salto_acumulado_10anios_pct']['str']} de <2 a 10+ años)", fontsize=10, fontweight="bold", color=NAVY, loc="left")
    ax2.set_xlabel("Salario Mensual USD (Barra = p25–p75 | Punto = Mediana)", fontsize=8.8)
    estilizar_ejes(ax2, "x")

    fig.suptitle(
        f"El salto a Senior + Lead en Get on Board ({CIFRAS['pub_tot_salto_pct']['str']}) y a 10+ años en LatAm ({CIFRAS['so_salto_acumulado_10anios_pct']['str']}) ensancha la banda p25–p75",
        fontsize=11.6,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    texto_pie = ("Bandas salariales agrupadas de Get on Board 2026 (Chile Local + Remoto sin país) y Stack Overflow LatAm 2024. Las barras representan el rango intercuartílico p25–p75 y los puntos la mediana. "
                 f"El salto del panel A mezcla dos alcances con distinta composición; solo en Chile Local, de Semi-Senior a Senior + Lead la mediana sube {CIFRAS['pub_cl_salto_semi_senior_lead_pct']['str']}.")
    pie_fuente(fig, texto_pie, gob=True, so=True)
    ajustar_con_pie(fig, 0.91)
    # con la disposición final de la figura
    for t_et, x_ancla, intentos in por_despejar:
        despejar_linea_vertical(fig, ax2, t_et, cl_med, x_ancla, intentos, "04_bandas_salariales_experiencia_p2.png")
    out = VIZ_DIR / "04_bandas_salariales_experiencia_p2.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 5: MODALIDADES Y CAUSALIDAD (P3 + Q12)
# =============================================================================
def fig_05_modalidades_y_causalidad() -> Path:
    """Visual 5 (P3 + Q12): Modalidades vs INE ESI 2025 + Composición Seniority (correlación no implica causalidad)."""
    p3_csv = pd.read_csv(RES_DIR / "resumen_p3_salarios_modalidad_vs_ine.csv").set_index(["fuente", "segmento"])
    q12_df = pd.read_csv(RES_DIR / "resumen_q12_modalidad_composicion_seniority.csv").set_index("modalidad_grupo")
    ine_usd = float(CIFRAS["ine_mediana_usd_ref"]["val"])

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.8), dpi=300)

    # Panel A: Modalidades vs INE
    ax = axes[0]
    items = [
        (f"SO LatAm: Presencial (N={int(p3_csv.loc[('Stack Overflow LatAm 2024 (Modalidad)', 'Presencial'), 'n'])})", p3_csv.loc[("Stack Overflow LatAm 2024 (Modalidad)", "Presencial"), "mediana_usd"], GRAY_MID),
        (f"SO LatAm: Híbrido (N={int(p3_csv.loc[('Stack Overflow LatAm 2024 (Modalidad)', 'Híbrido'), 'n'])})", p3_csv.loc[("Stack Overflow LatAm 2024 (Modalidad)", "Híbrido"), "mediana_usd"], TEAL),
        (f"SO LatAm: Remoto (N={int(p3_csv.loc[('Stack Overflow LatAm 2024 (Modalidad)', 'Remoto'), 'n'])})", p3_csv.loc[("Stack Overflow LatAm 2024 (Modalidad)", "Remoto"), "mediana_usd"], BLUE),
        (f"GOB: Presencial (N={int(p3_csv.loc[('Get on Board 2026 (Modalidad)', 'Presencial'), 'n'])})", p3_csv.loc[("Get on Board 2026 (Modalidad)", "Presencial"), "mediana_usd"], GRAY_MID),
        (f"GOB: Híbrido (N={int(p3_csv.loc[('Get on Board 2026 (Modalidad)', 'Híbrido'), 'n'])})", p3_csv.loc[("Get on Board 2026 (Modalidad)", "Híbrido"), "mediana_usd"], TEAL),
        (f"GOB: Remoto Total (N={int(p3_csv.loc[('Get on Board 2026 (Modalidad)', 'Remoto Total'), 'n'])})", p3_csv.loc[("Get on Board 2026 (Modalidad)", "Remoto Total"), "mediana_usd"], BLUE),
        (f"GOB: Remoto Local (N={int(p3_csv.loc[('Get on Board 2026 (Modalidad)', 'Remoto Local'), 'n'])})", p3_csv.loc[("Get on Board 2026 (Modalidad)", "Remoto Local"), "mediana_usd"], ORANGE),
    ]
    y = np.arange(len(items))
    vals = [x[1] for x in items]
    cols = [x[2] for x in items]
    ax.barh(y, vals, color=cols, height=0.60, zorder=3)
    ax.axvline(ine_usd, color="#991B1B", linestyle="--", linewidth=1.6, zorder=4)
    ax.text(ine_usd + 60, 6.72, f"INE ESI 2025 ref.: {dinero(ine_usd)} USD ({CIFRAS['ine_esi_mediana_clp']['str']})", color="#991B1B", fontsize=7.8, fontweight="bold")
    for idx, (_, v, _) in enumerate(items):
        ax.text(v + 70, idx, f"{dinero(v)} USD", va="center", fontsize=8.0, fontweight="bold", color=GRAY_DARK)
    ax.axhline(2.5, color=GRAY_LIGHT, linewidth=1.2, linestyle="-")
    ax.set_yticks(y)
    ax.set_yticklabels([x[0] for x in items], fontsize=8.4, fontweight="bold", color=GRAY_DARK)
    ax.set_xlim(0, ax.dataLim.x1 * 1.25)
    ax.set_ylim(-0.6, 7.2)
    ax.xaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax.set_title("A. Mediana Mensual USD (Línea punteada: INE ESI 2025 de referencia)", fontsize=9.6, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel("Mediana Salarial Mensual (USD)", fontsize=8.8)
    estilizar_ejes(ax, "x")

    # Panel B: Barras apiladas 100% — Composición Seniority en 2 grupos (política de publicación)
    ax2 = axes[1]
    mods = ["Presencial", "Híbrido", "Remoto Total", "Remoto Local"]
    sen = np.array([q12_df.loc[m, "pct_senior_lead"] for m in mods])
    jr = np.array([q12_df.loc[m, "pct_junior_trainee_semi_senior"] for m in mods])

    y2 = np.arange(len(mods))
    ax2.barh(y2, sen, color=NAVY, height=0.54, label=SENIOR_LEAD, zorder=3)
    ax2.barh(y2, jr, left=sen, color=BLUE, height=0.54, label=RESTO, zorder=3)

    for i in range(len(mods)):
        ax2.text(sen[i] / 2, i, f"{fmt_es_num(sen[i], 1)}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax2.text(sen[i] + jr[i] / 2, i, f"{fmt_es_num(jr[i], 1)}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")

    ax2.set_yticks(y2)
    ax2.set_yticklabels(mods, fontsize=9, fontweight="bold", color=GRAY_DARK)
    ax2.set_xlim(0, 105)
    ax2.set_xticks([0, 25, 50, 75, 100])
    ax2.xaxis.set_major_formatter(FuncFormatter(axis_fmt_pct))
    ax2.set_title("B. Composición Seniority (Correlación ≠ Causalidad)", fontsize=9.8, fontweight="bold", color=NAVY, loc="left")
    ax2.set_xlabel("% de ofertas por grupo de seniority (Get on Board)", fontsize=8.8)
    leg2 = ax2.legend(loc="upper center", bbox_to_anchor=(0.38, -0.22), ncol=2, frameon=False, fontsize=8.2)
    estilizar_ejes(ax2, "x")

    fig.suptitle(
        f"Remoto Local: mediana {CIFRAS['gob_remoto_local_salario_mediano']['usd']} con {fmt_es_num(CIFRAS['gob_remoto_local_pct_senior_lead']['val'], 1)}% de cargos Senior o Lead",
        fontsize=11.4,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    pie_fuente(fig, f"Dólar Observado al 2026-11-10 = {CIFRAS['dolar_observado_bcch']['str']} CLP/USD; mediana nacional INE ESI 2025 = {CIFRAS['ine_esi_mediana_clp']['str']}/mes. Fuentes: {cita_texto('bcch')} • {cita_texto('ine')}. Panel B: composición por seniority de cada modalidad (correlación no implica causalidad).", gob=True, so=True)
    fig.text(0.02, 0.925, f"Estratificación por Seniority (Q14): Senior + Lead Remoto sin país {CIFRAS['pub_rem_senior_lead_mediana']['str']} USD (N={CIFRAS['pub_rem_senior_lead_n']['str']}) vs. Chile Local {CIFRAS['pub_cl_senior_lead_mediana']['str']} USD (N={CIFRAS['pub_cl_senior_lead_n']['str']})", fontsize=8.2, color=NAVY, fontweight="bold", ha="left")
    ajustar_con_pie(fig, 0.90)
    leyenda_bajo_titulo_x(fig, ax2, leg2, 0.38)
    out = VIZ_DIR / "05_modalidades_vs_ine_y_causalidad_p3_q12.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 6: PAÍSES LATAM Y TAMAÑO DE EMPRESA (P4A)
# =============================================================================
def fig_06_latam_y_tamano_empresa() -> Path:
    """Visual 6 (P4A + Países): Barras horizontales Países LatAm N ≥ 30 y Barras verticales desde $0 OrgSize SO (Curso 6)."""
    paises = pd.read_csv(RES_DIR / "resumen_paises_so_latam_n30.csv").iloc[::-1].reset_index(drop=True)
    p4_tam = pd.read_csv(RES_DIR / "resumen_p4_tamano_empresa_so.csv")
    org = p4_tam[p4_tam["fuente"] == "Stack Overflow LatAm 2024 (Detalle)"].copy()
    order_org = [
        "Just me - I am a freelancer, sole proprietor, etc.",
        "2 to 9 employees",
        "10 to 19 employees",
        "20 to 99 employees",
        "100 to 499 employees",
        "500 to 999 employees",
        "1,000 to 4,999 employees",
        "5,000 to 9,999 employees",
        "10,000 or more employees",
    ]
    short_org = {
        "Just me - I am a freelancer, sole proprietor, etc.": "Freelancer",
        "2 to 9 employees": "2–9",
        "10 to 19 employees": "10–19",
        "20 to 99 employees": "20–99",
        "100 to 499 employees": "100–499",
        "500 to 999 employees": "500–999",
        "1,000 to 4,999 employees": "1k–4,9k",
        "5,000 to 9,999 employees": "5k–9,9k",
        "10,000 or more employees": "10k+",
    }
    org = org.set_index("segmento").loc[order_org].reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.6), dpi=300)

    # Panel A: 7 Países LatAm N ≥ 30 con IC 95% bootstrap
    ax = axes[0]
    cols_p = [ORANGE if p == "Chile" else (NAVY if p == "Uruguay" else BLUE) for p in paises["pais"]]
    tlc_csv = pd.read_csv(DESC_DIR / "Matriz_N30_19_Paises_LatAm.csv")
    ci_map = tlc_csv.set_index("pais")[["ic95_mediana_inf_usd", "ic95_mediana_sup_usd"]].to_dict(orient="index")

    err_lower = []
    err_upper = []
    for p, med in zip(paises["pais"], paises["mediana_usd"]):
        info = ci_map.get(p, {})
        inf_v = info.get("ic95_mediana_inf_usd")
        sup_v = info.get("ic95_mediana_sup_usd")
        if inf_v and not np.isnan(float(inf_v)):
            err_lower.append(max(0.0, med - float(inf_v)))
            err_upper.append(max(0.0, float(sup_v) - med))
        else:
            err_lower.append(0.0)
            err_upper.append(0.0)
    xerr = [err_lower, err_upper]

    ax.barh(range(len(paises)), paises["mediana_usd"], color=cols_p, height=0.6, zorder=3)
    # la barra de error de cada país en un color que contraste con su barra: sobre la barra azul oscuro de Uruguay, el
    # bigote azul oscuro no se veía (auditoría externa, m7)
    for i in range(len(paises)):
        ax.errorbar(float(paises["mediana_usd"].iloc[i]), i, xerr=[[xerr[0][i]], [xerr[1][i]]], fmt="none",
                    ecolor=AMBER if cols_p[i] == NAVY else NAVY, elinewidth=1.4, capsize=3.5, capthick=1.4, zorder=4)
    for i, r in paises.iterrows():
        # a continuación de su tapa, separado en puntos tipográficos (no en dólares): el aire no depende de la escala
        ax.annotate(f"{dinero(r['mediana_usd'])} USD (N={r['n']})", xy=(r["mediana_usd"] + xerr[1][i], i),
                    xytext=(DESPEJE_TAPA_PT, 0), textcoords="offset points", gid="rotulo_ic", va="center", fontsize=8.0, fontweight="bold", color=ORANGE_TEXTO if r["pais"] == "Chile" else GRAY_DARK)
    ax.set_yticks(range(len(paises)))
    ax.set_yticklabels(paises["pais"], fontsize=9.2, fontweight="bold", color=GRAY_DARK)
    ax.set_xlim(0, ax.dataLim.x1 * 1.4)
    ax.xaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax.set_title(f"A. Los {len(paises)} países LatAm con N ≥ 30 [IC 95% de la mediana (bootstrap)]", fontsize=9.8, fontweight="bold", color=NAVY, loc="left")
    ax.set_xlabel("Mediana Salarial Mensual USD (SO 2024)", fontsize=8.8)
    estilizar_ejes(ax, "x")

    # Panel B: Barras verticales desde $0 por tamaño granular OrgSize
    ax2 = axes[1]
    x = np.arange(len(org))
    cols_o = [BLUE for s in org["segmento"]]
    ax2.bar(x, org["mediana_usd"], width=0.62, color=cols_o, zorder=3)
    for i, r in org.iterrows():
        ax2.text(
            i,
            r["mediana_usd"] + 75,
            f"{dinero(r['mediana_usd'])}\nUSD\n(N={r['n']})",
            ha="center",
            va="bottom",
            fontsize=7.2,
            fontweight="bold",
            color=GRAY_DARK,
        )
    ax2.set_xticks(x)
    ax2.set_xticklabels([short_org[s] for s in org["segmento"]], fontsize=8.0, color=GRAY_DARK, fontweight="bold", rotation=20, ha="right")
    # Los 3 grupos que usa la respuesta escrita a P4 (pequeñas, medianas, grandes) se marcan sobre los tramos que los
    # forman, con su mediana y N; así el texto y el gráfico muestran lo mismo (hallazgo 12, ronda 21)
    grupos_tam = p4_tam[p4_tam["fuente"] == "Stack Overflow LatAm 2024 (Grupo)"].set_index("segmento")
    miembros = {"Freelancer o pequeña (1-99)": ["Freelancer", "2–9", "10–19", "20–99"], "Mediana (100-999)": ["100–499", "500–999"],
                "Grande (1.000+)": ["1k–4,9k", "5k–9,9k", "10k+"]}
    nombre_grupo = {"Freelancer o pequeña (1-99)": "Freelancer y 1–99", "Mediana (100-999)": "Medianas (100–999)", "Grande (1.000+)": "Grandes (1.000+)"}
    cortos = [short_org[s] for s in org["segmento"]]
    techo = float(org["mediana_usd"].max()) * 1.3
    for g, ms in miembros.items():
        idx = [cortos.index(m) for m in ms if m in cortos]
        if not idx or g not in grupos_tam.index:
            continue
        x0, x1 = min(idx) - 0.36, max(idx) + 0.36
        ax2.plot([x0, x0, x1, x1], [techo * 0.985, techo, techo, techo * 0.985], color=GRAY_MID, lw=0.9, zorder=2)
        rg = grupos_tam.loc[g]
        ax2.text((x0 + x1) / 2, techo * 1.012, f"{nombre_grupo[g]}\n{dinero(rg['mediana_usd'])} USD (N={int(rg['n'])})",
                 ha="center", va="bottom", fontsize=7.0, color=NAVY, fontweight="bold")
    ax2.set_ylim(0, techo * 1.17)
    ax2.yaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax2.set_title("B. Mediana por Tamaño de Empresa en LatAm (desde $0 USD)", fontsize=9.8, fontweight="bold", color=NAVY, loc="left")
    ax2.set_xlabel("Dotación de Empleados (Stack Overflow LatAm 2024)", fontsize=8.8)
    ax2.set_ylabel("Mediana Mensual USD", fontsize=8.8)
    estilizar_ejes(ax2, "y")

    fig.suptitle(
        f"Uruguay lidera; Chile ({CIFRAS['so_chile_salario_mediano']['usd']}, N={CIFRAS['so_chile_salarios_validos']['str']}) no muestra diferencias concluyentes con Argentina, México y Colombia",
        fontsize=11.2,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    pie_fuente(fig, f"Fuente: Stack Overflow Survey 2024 LatAm (19 países). Solo se muestran países con N ≥ 30 salarios válidos; en Panel B el tramo con menos respuestas tiene N={int(org['n'].min())}. Barras de error: IC 95% bootstrap.", so=True)
    ajustar_con_pie(fig, 0.91)
    out = VIZ_DIR / "06_paises_latam_y_tamano_empresa_p4.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# =============================================================================
# VISUAL 7: EVOLUCIÓN DSS EE.UU. (P4B)
# =============================================================================
def fig_07_evolucion_dss_2020_2024() -> Path:
    """Visual 7 (P4B): Líneas múltiples 2020–2024 en Data Science Salaries (residentes en EE.UU.)."""
    dss_clean = pd.read_csv(CLEAN_DIR / "DataScienceSalaries_2020_2024_20261111_v01_clean.csv")
    dss_us = dss_clean[dss_clean["employee_residence"] == "United States"]

    piv = dss_us.groupby(["work_year", "tamano_es"])["salario_mensual_usd"].median().unstack()
    tot_y = pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_temporal.csv").set_index("work_year")
    n_small_2024 = int(((dss_us["work_year"] == 2024) & (dss_us["tamano_es"] == "Pequeña (Small)")).sum())

    fig, ax = plt.subplots(figsize=(12.8, 6.4), dpi=300)
    years = [2020, 2021, 2022, 2023, 2024]

    n_tam = dss_us.groupby(["work_year", "tamano_es"]).size()
    umbral = int(CIFRAS["umbral_n30_n"]["val"])

    def serie(xs, ys, ns, color, marcador, ancho, etiqueta, z):
        """Dibuja una serie: los tramos que tocan un punto con N < 30 van punteados y esos puntos, sin relleno."""
        for (x0, y0, n0), (x1, y1, n1) in zip(zip(xs, ys, ns), list(zip(xs, ys, ns))[1:]):
            punteado = n0 < umbral or n1 < umbral
            ax.plot([x0, x1], [y0, y1], linestyle=":" if punteado else "-", linewidth=ancho * (0.85 if punteado else 1), color=color, zorder=z)
        for x, y, n in zip(xs, ys, ns):
            ax.plot([x], [y], marker=marcador, markersize=7, color=color, markerfacecolor=color if n >= umbral else "white",
                    markeredgewidth=1.6, linestyle="none", zorder=z + 1)
        ax.plot([], [], marker=marcador, color=color, linewidth=ancho, label=etiqueta)

    med_series = [float(tot_y.loc[y, "mediana_usd"]) for y in years]
    serie(years, med_series, [int(tot_y.loc[y, "n"]) for y in years], NAVY, "o", 3.0,
          f"Mediana Total EE.UU. (N={fmt_es_num(int(tot_y['n'].sum()), 0)})", 5)
    # cada serie por tamaño se corre un poco a un lado de su año: un punto que coincide con la mediana total ya no queda
    # tapado por ella (Empresas Medianas 2024; auditoría externa, m7)
    for col_t, color, marcador, nombre, corrimiento in (("Mediana (Medium)", BLUE, "s", "Empresas Medianas", -0.1),
                                                        ("Grande (Large)", TEAL, "^", "Empresas Grandes", 0.1),
                                                        ("Pequeña (Small)", ORANGE, "d", "Empresas Pequeñas", 0.2)):
        if col_t not in piv.columns:
            continue
        xs = [y for y in years if (y, col_t) in n_tam.index and pd.notna(piv.loc[y, col_t])]
        sin_datos = [str(y) for y in years if y not in xs]
        serie([y + corrimiento for y in xs], [float(piv.loc[y, col_t]) for y in xs], [int(n_tam[(y, col_t)]) for y in xs], color, marcador, 2.0,
              nombre + (f" (sin datos en {', '.join(sin_datos)})" if sin_datos else ""), 4)
    ax.plot([], [], linestyle=":", color=GRAY_MID, marker="o", markerfacecolor="white", label="Punteado y sin relleno: N < 30 (exploratorio)")

    ax.set_xticks(years)
    # margen a la izquierda de 2020: la etiqueta de ese punto puede ir a su izquierda, lejos de los marcadores de las
    # otras series que lo rodean (revisión independiente de la 1.21.1, #5)
    ax.set_xlim(years[0] - MARGEN_IZQ_ANIOS, years[-1] + MARGEN_DER_ANIOS)
    ax.set_xticklabels([f"2020\n(N={int(tot_y.loc[2020, 'n'])}, explor.)", f"2021\n(N={int(tot_y.loc[2021, 'n'])})", f"2022\n(N={int(tot_y.loc[2022, 'n'])})", f"2023\n(N={int(tot_y.loc[2023, 'n']):,})".replace(",", "."), f"2024\n(parcial, N={int(tot_y.loc[2024, 'n'])})"])
    ax.set_ylim(0, float(np.nanmax(piv.values)) * 1.15)
    ax.yaxis.set_major_formatter(FuncFormatter(axis_fmt_usd))
    ax.set_ylabel("Mediana Salarial Mensual (USD)", fontsize=9.5, color=GRAY_DARK)
    ax.set_xlabel("Año de Referencia (Data Science Salaries, residentes en EE.UU.)", fontsize=9.5, color=GRAY_DARK)
    estilizar_ejes(ax, "y")

    title_wrapped = envolver(
        f"Data Science Salaries, residentes en EE.UU. (2020–2024): Serie Anual de Referencia",
        width=65
    )
    fig.suptitle(
        title_wrapped,
        fontsize=11.3,
        fontweight="bold",
        color=NAVY,
        x=0.02,
        ha="left",
        y=0.97,
    )
    ax.legend(loc="lower right", frameon=False, fontsize=8.6)
    pie_fuente(
        fig,
        f"Fuente: {cita_texto('dss')}. Solo residentes en EE.UU., N={fmt_es_num(int(tot_y['n'].sum()), 0)}.\n" +
        "Regla N ≥ 30: los puntos con N < 30 (total y por tamaño de empresa) se muestran sin relleno y con trazo punteado, como exploratorios. "
        "Las series por tamaño se desplazan levemente a los lados de cada año para que ningún punto quede tapado.",
    )
    ajustar_con_pie(fig, 0.92)
    series = [(l.get_xdata(), l.get_ydata()) for l in ax.get_lines()]
    colocar_etiquetas(fig, ax, [(yr, float(tot_y.loc[yr, "mediana_usd"])) for yr in years],
                      # un punto exploratorio dice su N real, como el eje («N=28, explor.»), no solo «N<30» (Antigravity 1.21.4, m4)
                      [etiqueta_punto_dss(float(tot_y.loc[yr, "mediana_usd"]), int(tot_y.loc[yr, "n"])) for yr in years],
                      [60] * len(years), obstaculos=[ax.get_legend()], lineas=series,
                      estilo=dict(fontsize=8.0, fontweight="bold", color=NAVY))
    out = VIZ_DIR / "07_evolucion_dss_2020_2024_p4.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out



def etiqueta_punto_dss(mediana: float, n: int) -> str:
    """Rótulo de un punto de la serie DSS: un año con N < 30 dice su N real y que es exploratorio, igual que el eje."""
    return f"{dinero(mediana)} USD\n(N={fmt_es_num(n, 0)}, explor.)" if n < 30 else f"{dinero(mediana)} USD"

# =============================================================================
# GENERAR IMAGEN OG:IMAGE (1200x630)
# =============================================================================
def cajas_de_textos(fig, ax) -> list:
    """Cajas de cada texto en píxeles (origen arriba a la izquierda), con su color y tamaño: el validador (R117) mide en
    la imagen guardada el fondo real de cada caja y el contraste del texto."""
    fig.canvas.draw()
    rend, alto = fig.canvas.get_renderer(), fig.bbox.height
    return [{"texto": t.get_text(),
             "caja": [float(redondear(v, 1)) for v in (b.x0, alto - b.y1, b.x1, alto - b.y0)],
             "color": mcolors.to_hex(t.get_color()), "tamano_pt": float(t.get_fontsize()),
             "negrita": str(t.get_fontweight()) in ("bold", "700", "heavy", "black")}
            for t in ax.texts for b in [t.get_window_extent(rend)]]


def generar_og_image() -> Path:
    """Genera og_image_1200x630.png para Open Graph social preview."""
    fig = plt.figure(figsize=(12.0, 6.3), dpi=100, facecolor=NAVY)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=NAVY)
    ax.set_xlim(0, 1200)
    ax.set_ylim(0, 630)
    ax.axis("off")

    # Acentos visuales
    ax.add_patch(FancyBboxPatch((60, 100), 12, 430, boxstyle="square,pad=0", facecolor=AMBER, edgecolor="none"))
    ax.text(95, 480, "ESTUDIO DE CASO  •  CERTIFICADO DE ANÁLISIS DE DATOS DE GOOGLE", fontsize=15, fontweight="bold", color=AMBER)
    ax.text(95, 390, "Mercado Laboral & Salarios Tech", fontsize=38, fontweight="bold", color="white")
    ax.text(95, 330, "Chile & Latinoamérica (2024–2026)", fontsize=32, fontweight="bold", color="#93C5FD")
    ax.text(95, 255, "Habilidades Críticas • Bandas Salariales p25–p75 • Remoto y Chile Local • Regla N ≥ 30", fontsize=16, color="#E2E8F0")

    # Tarjetas métricas
    kpis = [
        (f"SQL {CIFRAS['gob_sql_pct']['str']}", "Tecnología #1 GOB"),
        (CIFRAS['pub_tot_senior_lead_mediana']['usd'], f"Senior + Lead (N={CIFRAS['pub_tot_senior_lead_n']['str']})"),
        (f"{CIFRAS['pub_tot_salto_pct']['str']}", "Salto Senior + Lead"),
        (f"N={CIFRAS['so_latam_salarios_validos']['str']}", "Salarios SO LatAm"),
    ]
    for idx, (val, lbl) in enumerate(kpis):
        x = 95 + idx * 260
        ax.add_patch(FancyBboxPatch((x, 110), 235, 95, boxstyle="round,pad=8", facecolor="#0F172A", edgecolor="#3B82F6", linewidth=1.5))
        ax.text(x + 117, 168, val, ha="center", fontsize=22, fontweight="bold", color=AMBER)
        ax.text(x + 117, 132, lbl, ha="center", fontsize=12, color="#CBD5E1")

    # Ronda 25 (mejora 6): el pie cita las fuentes con el productor único (renglon_texto), así Stack Overflow lleva su
    # licencia, y va en un gris claro legible sobre el azul marino (GRAY_MID daba 2,55:1)
    ax.text(95, 72, "Manuel Yáñez Orellana  •  jmryanez.github.io", fontsize=13, color="#CBD5E1")
    ax.text(95, 22, exigir_urls_seguras(renglon_texto({"gob", "so"}).replace(" • ", " •\n"), "og_image"), fontsize=10.5,
            color="#CBD5E1", va="bottom", linespacing=1.35)  # una cita por renglón, cortada en el separador

    out = BASE_DIR / "og_image_1200x630.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    CAJAS_IMAGEN[out.name] = cajas_de_textos(fig, ax)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=100)
    plt.close(fig)
    return out


def generar_portada_kaggle() -> Path:
    """Genera la portada del dataset de Kaggle (1600x800). Nombra las 4 fuentes con su cita (decisión D4): la portada
    hecha a mano omitía Data Science Salaries y no estaba en el repositorio."""
    fig = plt.figure(figsize=(16.0, 8.0), dpi=100, facecolor=NAVY)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=NAVY)
    ax.set_xlim(0, fig.bbox.width)  # el lienzo mide lo que la imagen, en píxeles
    ax.set_ylim(0, fig.bbox.height)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((720, 690), 160, 8, boxstyle="square,pad=0", facecolor=AMBER, edgecolor="none"))
    fuentes = {"so", "gob", "ine", "dss"}
    nombres = "Stack Overflow  •  Get on Board  •  INE  •  Data Science Salaries"
    for y, texto, tam, color, negrita in (
        (620, "ESTUDIO DE CASO  •  ANÁLISIS DE DATOS", 24, AMBER, "bold"),
        (500, "Mercado Laboral y Salarios Tech", 54, "white", "bold"),
        (395, "Chile y Latinoamérica 2024–2026", 42, "#93C5FD", "bold"),
        (285, nombres, 27, "#E2E8F0", "bold"),
    ):
        ax.text(800, y, texto, ha="center", va="center", fontsize=tam, color=color, fontweight=negrita)
    ax.text(800, 60, exigir_urls_seguras(renglon_texto(fuentes).replace(" • ", "\n"), "portada_kaggle"), ha="center",
            va="bottom", fontsize=13, color="#CBD5E1", linespacing=1.45)
    out = BASE_DIR / "portada_kaggle_1600x800.png"
    FUENTES_PNG[out.name] = fuentes_en_texto(fig)
    if FUENTES_PNG[out.name] != fuentes:
        raise RuntimeError(f"{out.name}: debe nombrar las 4 fuentes y nombra {sorted(FUENTES_PNG[out.name])}")
    CAJAS_IMAGEN[out.name] = cajas_de_textos(fig, ax)
    verificar_sin_solapes(fig, out.name)
    fig.savefig(out, dpi=100)
    plt.close(fig)
    return out


# =============================================================================
# EXCEL PARA TABLEAU Y DESCARGAS
# =============================================================================
N_MIN_GOB_PUBLICO = 5  # mínimo de ofertas por grupo para publicar agregados de Get on Board
_COLS_N_GOB = {"n", "n_salarios_validos", "n_ofertas", "gob_n_ofertas", "n_total_salarios", "n_ofertas_con_salario_valido"}
_COLS_EXTREMOS = {"min_usd", "max_usd", "min_mensual_usd", "max_mensual_usd"}
_HOJAS_SOLO_GOB = {"P1_Tecnologias", "P3_Modalidad_INE", "Q12_Seniority_Largo", "Q13_Categorias_GOB"}


def _gob_solo_agregado(df: pd.DataFrame, hoja_gob: bool) -> pd.DataFrame:
    """Get on Board solo como agregado público: sin mínimos/máximos y sin grupos con N < 5 (términos de su API)."""
    df = df.copy()
    if hoja_gob:
        es_gob = pd.Series(True, index=df.index)
    elif "fuente" in df.columns:
        es_gob = df["fuente"].astype(str).str.contains("Get on Board", na=False)
    else:
        return df
    extremos = [c for c in df.columns if c.lower() in _COLS_EXTREMOS]
    if hoja_gob:
        df = df.drop(columns=extremos)
    else:
        for c in extremos:
            df[c] = df[c].where(~es_gob)
    for c in [c for c in df.columns if c.lower() in _COLS_N_GOB]:
        quitar = es_gob & (pd.to_numeric(df[c], errors="coerce") < N_MIN_GOB_PUBLICO)
        df = df[~quitar]
        es_gob = es_gob[~quitar]
    return df.reset_index(drop=True)


def _fijar_fecha_xlsx(ruta: Path) -> None:
    """Deja fijas las fechas internas del Excel para que el archivo sea idéntico en cada ejecución (README reproducible)."""
    fecha = f"{CIFRAS['meta_fecha_estudio']['str']}T00:00:00Z".encode()
    with zipfile.ZipFile(ruta) as zin:
        items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, datos in items:
            if info.filename == "docProps/core.xml":
                datos = re.sub(rb"(<dcterms:(?:created|modified)[^>]*>)[^<]*(<)", lambda m: m.group(1) + fecha + m.group(2), datos)
            info.date_time = (1980, 1, 1, 0, 0, 0)
            zout.writestr(info, datos)


# Hojas que el libro publicado en Tableau Public usa como fuentes de datos (capturadas en su editor; versión 1.21.1)
HOJAS_TABLERO = json.loads((BASE_DIR / "scripts/tableau_fuentes_de_datos.json").read_text(encoding="utf-8"))["hojas"]


def _lista_es(xs) -> str:
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


def exportar_excel_tableau() -> Path:
    """Genera el Excel para Tableau Public desde los resúmenes públicos (nunca desde una copia congelada): cada hoja
    lleva su fuente con enlace y cumple la regla única de publicación de Get on Board."""
    xlsx_path = SHARE_DIR / "Datos_Consolidados_Tableau_Public.xlsx"
    nota = pd.DataFrame(
        {
            "Regla_de_Uso_en_Tableau_Public": [
                "1. Nunca promediar ni sumar juntas filas de poblaciones distintas (Get on Board 2026, Stack Overflow 2024, DSS 2020-2024 e INE ESI 2025).",
                "2. ¿Qué es N y N ≥ 30 (Curso 4)? N es el conteo exacto de observaciones válidas en un grupo; 30 es el mínimo práctico del curso para concluir; no corrige sesgos de la muestra.",
                f"3. Derivadas de N: (a) N total de universo vs. N salarios válidos (ej. GOB N={CIFRAS['gob_total_scope']['val']} ofertas vs. N={CIFRAS['gob_salarios_validos']['val']} con sueldo válido); (b) N < 30 / cumple_n30=False = exploratorio sin inferencia (ej. Junior + Trainee Chile Local N={CIFRAS['pub_cl_junior_trainee_n']['val']}); (c) grupo sin observaciones = sin datos; (d) en Get on Board no se publican mínimos, máximos ni promedios; los grupos con N < 15 solo muestran su N y los conteos de 1 a 4 ofertas no se publican, para no exponer ofertas individuales. Fuente de las ofertas: https://www.getonbrd.com (cada hoja trae su columna fuente_url).",
                "4. Usar las hojas como fuentes independientes o tablas complementarias.",
                f"5. Tipo de cambio referencial oficial: Dólar Observado al 2026-11-10 = {CIFRAS['dolar_observado_bcch']['str']} CLP/USD. Fuente: {cita_texto('bcch')}.",
                "6. Licencias: Stack Overflow y Data Science Salaries se comparten con ODbL 1.0 (la base) / DbCL 1.0 (los contenidos); de Get on Board solo se publican estadísticas agregadas, por los términos de su API pública. Detalle de cada fuente: descargas/LEEME_Licencias.txt del repositorio.",
                f"7. El tablero publicado en Tableau Public usa como fuentes de datos las hojas {_lista_es(HOJAS_TABLERO)}; las demás hojas son tablas complementarias para quien descargue este archivo (por ejemplo, P4_Tamano_DSS trae la serie anual 2020-2024 del dataset Data Science Salaries 2024 (Kaggle), solo residentes en EE.UU.).",
                "8. Data Science Salaries (hojas P2_Experiencia y P4_Tamano_DSS): los salarios de 2020 a 2024 van en dólares nominales de cada año, sin ajustar por inflación, y 2024 es un año parcial. Las bandas por experiencia que juntan esos años sirven para comparar niveles entre sí, no como sueldo actual.",
                f"9. Versión del estudio: {CIFRAS['meta_version']['str']} ({CIFRAS['meta_fecha_estudio']['str']}).",
            ]
        }
    )

    # Matriz de países con ISO3
    iso3_map = {
        "Brasil": "BRA", "Argentina": "ARG", "México": "MEX", "Colombia": "COL",
        "Chile": "CHL", "Perú": "PER", "Uruguay": "URY", "Costa Rica": "CRI",
        "Ecuador": "ECU", "Guatemala": "GTM", "Bolivia": "BOL",
        "República Dominicana": "DOM", "Venezuela": "VEN", "Panamá": "PAN",
        "Paraguay": "PRY", "El Salvador": "SLV", "Honduras": "HND",
        "Nicaragua": "NIC", "Cuba": "CUB"
    }
    mapa_csv = DESC_DIR / "Matriz_N30_19_Paises_LatAm.csv"
    df_paises = pd.read_csv(mapa_csv)
    df_paises["iso3"] = df_paises["pais"].map(iso3_map)
    df_paises["fuente_salario"] = "Stack Overflow LatAm 2024"

    # Versión en formato largo de P1
    df_p1 = pd.read_csv(RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv")
    df_p1 = _gob_solo_agregado(df_p1[df_p1["gob_n_ofertas"].notna()], True)
    p1_long = []
    for _, r in df_p1.iterrows():
        p1_long.append({"tecnologia": r["tecnologia"], "tipo_tecnologia": r["tipo_tecnologia"], "poblacion": "Get on Board Total (Ofertas)", "n_universo": CIFRAS['gob_total_scope']['val'], "porcentaje": r["pct_demanda_gob_total"], "moe_pp": None})
        p1_long.append({"tecnologia": r["tecnologia"], "tipo_tecnologia": r["tipo_tecnologia"], "poblacion": "Stack Overflow Chile (Uso)", "n_universo": CIFRAS['so_chile_total']['val'], "porcentaje": r["pct_adopcion_chile"], "moe_pp": r.get("moe95_pp_chile")})
        p1_long.append({"tecnologia": r["tecnologia"], "tipo_tecnologia": r["tipo_tecnologia"], "poblacion": "Stack Overflow LatAm (Uso)", "n_universo": CIFRAS['so_latam_total']['val'], "porcentaje": r["pct_adopcion_latam"], "moe_pp": r.get("moe95_pp_latam")})
    df_p1_long = pd.DataFrame(p1_long)

    # Versión en formato largo de Q12
    df_q12 = pd.read_csv(RES_DIR / "resumen_q12_modalidad_composicion_seniority.csv")
    q12_long = []
    for _, r in df_q12.iterrows():
        m = r["modalidad_grupo"]
        tot = r["n_salarios_validos"]
        q12_long.append({"modalidad_grupo": m, "n_salarios_validos": tot, "seniority": SENIOR_LEAD, "pct": r["pct_senior_lead"]})
        q12_long.append({"modalidad_grupo": m, "n_salarios_validos": tot, "seniority": RESTO, "pct": r["pct_junior_trainee_semi_senior"]})
    df_q12_long = pd.DataFrame(q12_long)

    # Hoja DSS_Anio_Tamano en formato largo
    df_dss_anio_tam = pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_anio_tamano.csv")

    sheets = {
        "LEEME_Poblaciones": nota,
        "P1_Tecnologias_Largo": df_p1_long,
        "P1_Tecnologias": df_p1,
        "P2_Experiencia": pd.concat([pd.read_csv(RES_DIR / "resumen_pub_p2_gob_total.csv"),
                                     pd.read_csv(RES_DIR / "resumen_p2_salarios_experiencia.csv").query("not fuente.str.startswith('Get on Board')", engine="python")],
                                    ignore_index=True),
        "P3_Modalidad_INE": pd.read_csv(RES_DIR / "resumen_pub_p3_comparacion_ine_chile_local.csv"),
        "DSS_Anio_Tamano": df_dss_anio_tam,
        "P4_Tamano_DSS": pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_temporal.csv"),
        # tamaño de empresa en Stack Overflow LatAm: los 3 grupos de la respuesta a P4 y los 9 tramos del gráfico 06
        "P4_Tamano_Empresa_SO": pd.read_csv(RES_DIR / "resumen_p4_tamano_empresa_so.csv"),
        "SO_Paises_LatAm_N30": pd.read_csv(RES_DIR / "resumen_paises_so_latam_n30.csv"),
        "Q11_Tech_vs_Salario": pd.read_csv(RES_DIR / "resumen_q11_tecnologia_vs_salario.csv"),
        "Q12_Seniority_Largo": df_q12_long,
        "Q13_Categorias_GOB": suprimir_n_menor(pd.read_csv(RES_DIR / "resumen_q13_gob_categorias.csv")),
        "Mapa_LatAm_19_Paises": df_paises,
    }

    _faltan = [h for h in HOJAS_TABLERO if h not in sheets]
    if _faltan:
        raise ValueError(f"el Excel no trae hojas que usa el tablero de Tableau Public: {_faltan}")
    for _nombre in list(sheets):
        sheets[_nombre] = _gob_solo_agregado(sheets[_nombre], _nombre in _HOJAS_SOLO_GOB)
        _d = sheets[_nombre]
        if _nombre != "LEEME_Poblaciones":
            # la fuente con enlace va en cada fila, con todas las fuentes de sus datos (registro único, regla R81)
            _de_hoja = {"gob"} if _nombre in _HOJAS_SOLO_GOB else ({"so"} if _nombre.startswith(("SO_", "Mapa_LatAm")) else ({"dss"} if "DSS" in _nombre else None))
            _d = sheets[_nombre] = sellar_fuentes(_d, _nombre, _de_hoja)
        if "fuente_url" in _d.columns:
            _d["fuente_url"] = _d.pop("fuente_url")  # siempre la última columna
    # Celdas vacías: cada hoja se comprueba contra scripts/celdas_vacias.json y la explicación va a LEEME_Poblaciones
    _reg_vac = celdas_vacias.cargar()
    _sobran = sorted(set(_reg_vac["tableau"]) - set(sheets))
    if _sobran:
        raise ValueError(f"celdas_vacias.json explica hojas que el Excel no tiene: {', '.join(_sobran)}")
    for _nombre, _df in sheets.items():
        celdas_vacias.comprobar(_df, _reg_vac["tableau"].get(_nombre, {}), _nombre)
    # ronda 24: el número de la sección de celdas vacías sigue a la última regla escrita (no un número fijo que choca)
    _num = str(len(sheets["LEEME_Poblaciones"]) + 1)
    if any(str(x).startswith(f"{_num}.") for x in sheets["LEEME_Poblaciones"].iloc[:, 0]):
        raise ValueError(f"LEEME_Poblaciones: la sección {_num} ya existe")
    _filas = [f"{_num}. {_reg_vac['encabezado_tableau']}"]
    for _nombre in sheets:
        for _col, _e in _reg_vac["tableau"].get(_nombre, {}).items():
            _filas.append(f"{_num}.{len(_filas)} Hoja {_nombre}, columna {_col}: {_e['texto']}")
    sheets["LEEME_Poblaciones"] = pd.concat([sheets["LEEME_Poblaciones"], pd.DataFrame({"Regla_de_Uso_en_Tableau_Public": _filas})],
                                            ignore_index=True)
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        for name, dframe in sheets.items():
            dframe.to_excel(writer, sheet_name=name[:31], index=False)
            _dar_formato_de_lectura(writer.sheets[name[:31]])
        # Ronda 25 (revisión del plan, corrección 18): autor y título del libro (openpyxl dejaba «openpyxl» como autor)
        writer.book.properties.creator = "Manuel Yáñez Orellana"
        writer.book.properties.lastModifiedBy = "Manuel Yáñez Orellana"
        writer.book.properties.title = "Datos consolidados para Tableau Public: Mercado Tech Chile y LatAm 2024-2026"

    _fijar_fecha_xlsx(xlsx_path)
    shutil.copyfile(xlsx_path, DESC_DIR / "Datos_Consolidados_Tableau_Public.xlsx")
    return xlsx_path


ANCHO_MAXIMO_COLUMNA = 60  # caracteres; los textos más largos se reparten en varias líneas
ANCHO_LEEME = 120


def _dar_formato_de_lectura(hoja) -> None:
    """Cada columna se abre con el ancho de su texto más largo y el encabezado queda fijo; no cambia ningún dato."""
    maximo = ANCHO_LEEME if hoja.max_column == 1 else ANCHO_MAXIMO_COLUMNA
    for columna in hoja.iter_cols():
        textos = [numero(c.value, 2) if isinstance(c.value, float) else str(c.value)
                  for c in columna if c.value is not None]
        largo = max(map(len, textos), default=0) + 2
        hoja.column_dimensions[columna[0].column_letter].width = min(largo, maximo)
        if largo > maximo:
            for c in columna:
                c.alignment = Alignment(wrap_text=True, vertical="top", horizontal=c.alignment.horizontal)
    hoja.freeze_panes = "A2"


# =============================================================================
# PRESENTACIÓN EJECUTIVA PDF (14 SLIDES)
# =============================================================================
def render_deck_ejecutivo_pdf(viz_paths: list[Path]) -> Path:
    """Genera la Presentación Ejecutiva 16:9 (~30 min, 14 slides) siguiendo la estructura del Curso 6."""
    import tempfile
    tmp_pdf = Path(tempfile.gettempdir()) / "temp_deck_14slides.pdf"
    pdf_path = SHARE_DIR / "05_Presentacion_Ejecutiva_30min.pdf"

    def new_slide(bg="#FFFFFF"):
        fig = plt.figure(figsize=(13.333, 7.5), dpi=200, facecolor=bg)
        ax = fig.add_axes([0, 0, 1, 1], facecolor=bg)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.axis("off")
        return fig, ax

    def poner_pie(fig, ax, claves) -> float:
        """Pie de fuentes de la diapositiva; devuelve su borde superior medido (fracción de la figura)."""
        usadas = [nombre for clave, rx, nombre in _FUENTES_DIAPO if clave in claves]
        fig._pie_diapo = True
        if not usadas:
            return 0.04
        pie = "Fuentes: " + " • ".join(usadas) + "."
        txt = ax.text(3.2, 4.3, "\n".join(envolver_lineas(pie, 175)), ha="left", va="bottom", fontsize=7.4, color=GRAY_MID)
        fig.canvas.draw()
        return txt.get_window_extent(fig.canvas.get_renderer()).y1 / fig.bbox.height

    def guardar_diapo(pdf, fig, ax, fuentes_img=()):
        if not getattr(fig, "_pie_diapo", False):
            poner_pie(fig, ax, fuentes_en_texto(fig) | set(fuentes_img))
        verificar_sin_solapes(fig, f"diapositiva {pdf.get_pagecount() + 1}")
        pdf.savefig(fig)
        plt.close(fig)

    def header(ax, kicker: str, title: str, page_num: int):
        ax.add_patch(FancyBboxPatch((0, 96.5), 100, 3.5, boxstyle="square,pad=0", facecolor=NAVY, edgecolor="none"))
        ax.text(3.2, 92.2, kicker.upper(), fontsize=10.5, fontweight="bold", color=ORANGE_TEXTO)
        ax.text(3.2, 87.2, title, fontsize=17.0, fontweight="bold", color=NAVY)
        ax.plot([3.2, 96.8], [85.0, 85.0], color=GRAY_LIGHT, linewidth=1.2)
        ax.text(96.8, 2.0, f"Diapositiva {page_num} / 14  •  Manuel Yáñez Orellana  •  {CIFRAS['meta_fecha_estudio']['str']}", ha="right", fontsize=9.0, color=GRAY_MID)

    def embed_img(fig, img_path: Path, piso: float = 0.06, techo: float = 0.83):
        """Pega el gráfico entre el pie de fuentes medido (piso) y la línea del título (techo)."""
        iax = fig.add_axes((0.03, piso + 0.008, 0.94, techo - piso - 0.008))
        _img = plt.imread(img_path)
        _img = _img[int(RECORTE_TITULO_PNG.get(Path(img_path).name, 0.0) * _img.shape[0]):]
        iax.imshow(_img)
        iax.axis("off")

    # Ronda 25 (mejora 13): el PDF declara título, autor y asunto (antes solo traía Creator y Producer de Matplotlib)
    _meta_pdf = {"Title": "Mercado Laboral y Salarios en Tecnología: Chile y Latinoamérica (2024–2026)",
                 "Author": "Manuel Yáñez Orellana",
                 "Subject": f"Presentación ejecutiva del estudio de caso, versión {CIFRAS['meta_version']['str']}",
                 "Keywords": "Google Data Analytics; Get on Board; Stack Overflow; Chile; LatAm"}
    with PdfPages(tmp_pdf, metadata=_meta_pdf) as pdf:
        # Slide 1: Portada
        f, ax = new_slide(NAVY)
        ax.add_patch(FancyBboxPatch((4, 18), 1.0, 62, boxstyle="square,pad=0", facecolor=AMBER, edgecolor="none"))
        ax.text(7.5, 67, "ESTUDIO DE CASO  •  CERTIFICADO PROFESIONAL DE ANÁLISIS DE DATOS DE GOOGLE", fontsize=12.0, fontweight="bold", color=AMBER)
        ax.text(7.5, 52, "Mercado Laboral y Salarios en Tecnología:\nChile y Latinoamérica (2024–2026)", fontsize=27, fontweight="bold", color="white", linespacing=1.25)
        ax.text(7.5, 39, "Demanda y Adopción de Tecnologías, Bandas Salariales por Experiencia, Modalidad y Tamaño de Empresa", fontsize=14, color="#E2E8F0")
        ax.text(7.5, 25, f"Presentado por: Manuel Yáñez Orellana   |   Caso de estudio simulado (ejercicio académico)\nFecha: {CIFRAS['meta_fecha_estudio']['str']}   |   Versión {CIFRAS['meta_version']['str']}   |   Exposición Ejecutiva: 30 minutos", fontsize=11.5, color="#CBD5E1", linespacing=1.5)
        ax.text(7.5, 10, f"Tablero interactivo: {URL_TABLEAU}\nSitio del estudio: {URL_SITIO}", fontsize=10, color="#CBD5E1", linespacing=1.5)
        guardar_diapo(pdf, f, ax)

        # Slide 2: Agenda
        f, ax = new_slide()
        header(ax, "Hoja de Ruta • Curso 6 (Módulo 4)", f"Agenda de la Sesión Ejecutiva (30 minutos: {'+'.join(str(b['minutos']) for b in CIFRAS['agenda_sesion_30min']['bloques'])})", 2)
        agenda_data = CIFRAS["agenda_sesion_30min"]["bloques"]
        agenda = []
        for b in agenda_data:
            agenda.append((b["bloque"], b["duracion"], b["titulo"], b["descripcion"]))
        for i, (num, dur, tit, desc) in enumerate(agenda):
            y = 73 - i * 11.2
            ax.add_patch(FancyBboxPatch((4, y - 3.2), 92, 9.0, boxstyle="round,pad=0.4", facecolor=BG_PANEL, edgecolor=GRAY_LIGHT, linewidth=0.8))
            ax.text(6.5, y + 1.2, num, fontsize=14, fontweight="bold", color=BLUE)
            ax.text(12.5, y + 1.2, dur, fontsize=11, fontweight="bold", color=ORANGE_TEXTO)
            ax.text(21.5, y + 1.2, tit, fontsize=12.5, fontweight="bold", color=NAVY)
            ax.text(21.5, y - 1.5, desc, fontsize=10.5, color=GRAY_DARK)
        guardar_diapo(pdf, f, ax)

        # Slide 3: Hipótesis, Datos y Reglas
        f, ax = new_slide()
        header(ax, "Fase 1: Preguntar (Ask)", "Tarea Empresarial, Hipótesis Inicial y Control Metodológico", 3)
        cards = [
            ("TAREA EMPRESARIAL", f"Cuantificar demanda tech vigente en Get on Board ({CIFRAS['gob_total_scope']['str']} vacantes en alcance), adopción en Stack Overflow 2024 ({CIFRAS['so_latam_total']['str']} LatAm), serie DSS EE.UU. y línea base INE ESI 2025 para orientar mallas curriculares y calibrar bandas.", NAVY),
            ("HIPÓTESIS INICIAL", "El lenguaje #1 domina la empleabilidad base, pero las especializaciones Cloud y las ofertas remotas, con más cargos Senior + Lead, podrían explicar las diferencias salariales frente al mercado presencial local (hipótesis que el análisis contrasta).", BLUE),
            ("MÉTRICAS Y CONTROL", f"• Meta #1: Tecnologías ≥ {META_STR} presencia.\n• Meta #2: Regla N ≥ 30 del curso (no garantiza representatividad).\n• Meta #3: Mediana USD y cuartiles p25–p75.\n• Referencia oficial BCCh: {dinero(CIFRAS['dolar_observado_bcch']['val'], 2)} CLP/USD.", TEAL),
        ]
        for idx, (ctit, cbody, col) in enumerate(cards):
            x = 4 + idx * 31.5
            ax.add_patch(FancyBboxPatch((x, 38), 29.5, 42, boxstyle="round,pad=0.6", facecolor=BG_PANEL, edgecolor=col, linewidth=1.6))
            ax.text(x + 1.8, 74, ctit, fontsize=12.0, fontweight="bold", color=COLOR_TEXTO.get(col, col))
            wrapped_lines = "\n".join(envolver(line, 34) for line in cbody.split("\n"))
            ax.text(x + 1.8, 69, wrapped_lines, fontsize=10.2, color=GRAY_DARK, va="top", linespacing=1.42)

        kpis = [
            (f"{CIFRAS['gob_total_scope']['str']} / {CIFRAS['gob_salarios_validos']['str']}", "Vacantes GOB / Salarios válidos"),
            (f"{CIFRAS['so_latam_total']['str']} / {CIFRAS['so_latam_salarios_validos']['str']}", "Encuestados SO / Salarios válidos"),
            (f"{dinero(CIFRAS['ine_mediana_clp']['val'])} CLP", "Mediana Nacional INE ESI 2025"),
            (f"{dinero(CIFRAS['gob_salario_mediano_total']['val'])} USD", f"Mediana General GOB (N={CIFRAS['gob_salarios_validos']['val']})"),
        ]
        for idx, (kval, klbl) in enumerate(kpis):
            x = 4 + idx * 23.5
            # ronda 25: las tarjetas empiezan sobre el pie de fuentes de 3 renglones (antes el pie quedaba sobre la tarjeta)
            ax.add_patch(FancyBboxPatch((x, 13.0), 21.5, 20.0, boxstyle="round,pad=0.5", facecolor=NAVY, edgecolor="none"))
            ax.text(x + 10.75, 25.0, kval, ha="center", fontsize=15, fontweight="bold", color=AMBER)
            ax.text(x + 10.75, 17.5, envolver(klbl, 22), ha="center", va="center", fontsize=9.8, color="white")
        guardar_diapo(pdf, f, ax)

        # Slides 4..10: Los 7 visuales
        slide_specs = [
            ("Pregunta 1 • Demanda vs. Adopción Real", f"Visual 1: Solo {N_TOP_META} Tecnologías Superan el {META_STR} de Demanda en Ofertas GOB", 4, viz_paths[0], ("gob", "so")),
            ("Profundización Q11 • Matriz Volumen vs. Salario", "Visual 2: Cloud con Medianas Más Altas, sin Diferencia Concluyente dentro de Senior + Lead", 5, viz_paths[1], ("gob", "so")),
            ("Pregunta 1 • Mapa de Intensidad por Mercado", "Visual 3: Mapa de Calor — Chile Local vs. Remoto sin País Declarado vs. LatAm", 6, viz_paths[2], ("gob", "so")),
            ("Pregunta 2 • Bandas Salariales por Experiencia", f"Visual 4: Progresión p25–p75 ({CIFRAS['pub_tot_salto_pct']['str']} a Senior + Lead, Chile Local y remotas juntas)", 7, viz_paths[3], ("gob", "so")),
            ("Pregunta 3 + Q12 • Modalidad y Composición por Seniority", f"Visual 5: Remoto Local ({CIFRAS['gob_remoto_local_salario_mediano']['usd']}) con {fmt_es_num(CIFRAS['gob_remoto_local_pct_senior_lead']['val'], 1)}% de Cargos Senior o Lead", 8, viz_paths[4], ("gob", "so", "ine", "bcch")),
            ("Pregunta 4A • Chile en LatAm y Tamaño de Empresa", f"Visual 6: Chile ({CIFRAS['so_chile_salario_mediano']['usd']}) sin diferencias concluyentes con Argentina, México y Colombia", 9, viz_paths[5], ("so",)),
            ("Pregunta 4B • Serie Histórica Internacional DSS", f"Visual 7: Data Science Salaries en EE.UU. 2020–2024 (2024 Parcial, N={CIFRAS['dss_eeuu_2024_n']['val']})", 10, viz_paths[6], ("dss",)),
        ]
        for kick, tit, pg, vpath, fuentes_img in slide_specs:
            f, ax = new_slide()
            header(ax, kick, tit, pg)
            claves = fuentes_en_texto(f) | set(fuentes_img) | FUENTES_PNG[Path(vpath).name]
            embed_img(f, vpath, piso=poner_pie(f, ax, claves))
            guardar_diapo(pdf, f, ax)

        # Slide 11: Limitaciones de Datos y Control de Sesgos (ANTES de recomendaciones)
        f, ax = new_slide()
        header(ax, "Evaluación Metodológica • Curso 6 (Módulo 4)", "Limitaciones de Datos, Control de Sesgos y Validez Estadística", 11)
        n_paises_exploratorios = int((~pd.read_csv(DESC_DIR / "Matriz_N30_19_Paises_LatAm.csv")["cumple_n30"].astype(bool)).sum())
        notes = [
            ("Autoselección y Asimetría Informativa", f"En Get on Board, solo el {CIFRAS['gob_pct_con_salario']['str']} de los avisos ({CIFRAS['gob_salarios_validos']['str']} de {CIFRAS['gob_total_scope']['str']}) publica un sueldo válido para el análisis. No se sabe cómo pagan las ofertas que no publican sueldo."),
            ("No Especificación Bruto / Líquido", "Get on Board no reporta si los montos corresponden a sueldo bruto o líquido. Stack Overflow declara ingresos anuales brutos convertidos con tipos de cambio históricos."),
            ("Regla N ≥ 30 y Submuestras Exploratorias", f"Submuestras con N < 30 ({n_paises_exploratorios} países LatAm) son exploratorias: con la regla N ≥ 30 del curso no se sacan conclusiones de ellas."),
            ("Correlación ≠ Causalidad y Alcance", f"Entre cargos Senior + Lead, Remoto sin país supera a Chile Local en {CIFRAS['pub_ic_senior_lead_diff']['str']} USD ({CIFRAS['pub_ic_senior_lead_diff']['ic']}): la mayor proporción Senior o Lead en las remotas ({CIFRAS['gob_rem_sin_pais_senior_lead_pct']['str']} frente a {CIFRAS['gob_chile_local_senior_lead_pct']['str']} en Chile Local) no explica toda la brecha. Modalidad y alcance son la misma partición, así que no se pueden separar."),
        ]
        for idx, (ntit, nbody) in enumerate(notes):
            row = idx // 2
            col_i = idx % 2
            x = 4 + col_i * 47
            y = 48 - row * 34
            ax.add_patch(FancyBboxPatch((x, y), 44.5, 30, boxstyle="round,pad=0.5", facecolor=BG_PANEL, edgecolor=GRAY_LIGHT, linewidth=1.2))
            ax.text(x + 1.8, y + 23.5, ntit, fontsize=12.0, fontweight="bold", color=NAVY)
            ax.text(x + 1.8, y + 19.0, envolver(nbody, 50), fontsize=10.2, color=GRAY_DARK, va="top", linespacing=1.45)
        guardar_diapo(pdf, f, ax)

        # Slide 12: Recomendaciones Estratégicas y Plan de Acción
        f, ax = new_slide()
        header(ax, "Conclusiones y Acciones • Fase 6 (Actuar)", "Recomendaciones Estratégicas Prioritarias (Qué / Quién / Cuándo)", 12)
        # Las 3 recomendaciones, responsables, plazos e indicadores son los del plan de acción (README, sitio y documento 06)
        plan = plan_de_accion()
        recs = [
            (
                "1. ALINEAR EL CURRÍCULO\n(Academia • Mes 1)",
                [
                    f"• {plan[0]['que']}",
                    f"• Demanda: SQL {CIFRAS['gob_sql_pct']['str']}, AWS {CIFRAS['gob_aws_pct']['str']} y Python {CIFRAS['gob_python_pct']['str']} de las ofertas.",
                    f"• KPI: {plan[0]['kpi']}",
                ],
                NAVY,
            ),
            (
                "2. BANDAS POR ALCANCE\n(Consultora de RRHH • Mes 2)",
                [
                    f"• {plan[1]['que']}",
                    f"• Chile Local: Semi-Senior {CIFRAS['pub_cl_semi_senior_p25']['str']}–{CIFRAS['pub_cl_semi_senior_p75']['str']} USD y Senior + Lead {CIFRAS['pub_cl_senior_lead_p25']['str']}–{CIFRAS['pub_cl_senior_lead_p75']['str']} USD.",
                    f"• KPI: {plan[1]['kpi']}",
                ],
                TEAL,
            ),
            (
                "3. RUTAS HACIA SENIOR + LEAD\n(Academia y Consultora • Mes 3)",
                [
                    f"• {plan[2]['que']}",
                    f"• KPI: {plan[2]['kpi']}",
                ],
                ORANGE,
            ),
        ]
        for idx, (rtit, bullets, col) in enumerate(recs):
            x = 4 + idx * 31.5
            ax.add_patch(FancyBboxPatch((x, 14), 29.5, 66, boxstyle="round,pad=0.6", facecolor=BG_PANEL, edgecolor=col, linewidth=1.6))
            ax.text(x + 1.8, 73.5, rtit, fontsize=11.2, fontweight="bold", color=COLOR_TEXTO.get(col, col), linespacing=1.35)
            y_cursor = 61.5
            for b in bullets:
                wrapped = envolver(b, 36)
                ax.text(x + 1.8, y_cursor, wrapped, fontsize=9.6, color=GRAY_DARK, va="top", linespacing=1.35)
                y_cursor -= (wrapped.count("\n") + 1) * 3.6 + 2.4
            if y_cursor < 15:
                raise RuntimeError(f"Diapositiva 12: el texto de «{rtit.splitlines()[0]}» no cabe en su caja")
        guardar_diapo(pdf, f, ax, ("gob",))

        # Slide 13: Indicadores de Seguimiento y Monitoreo (NUEVA SLIDE)
        f, ax = new_slide()
        header(ax, "Gobernanza y Control • Fase 6 (Actuar)", "Indicadores Clave de Seguimiento (KPIs a 30, 60 y 90 Días)", 13)
        indicadores = [
            ("Cobertura curricular (Recomendación 1)", f"KPI: {plan[0]['kpi']}", plan[0]['cuando'], BLUE),
            ("Bandas por alcance (Recomendación 2)", f"KPI: {plan[1]['kpi']}", plan[1]['cuando'], TEAL),
            ("Rutas hacia Senior + Lead (Recomendación 3)", f"KPI: {plan[2]['kpi']}", plan[2]['cuando'], NAVY),
            ("Control metodológico (todas)", "Fijar bandas solo con grupos de N ≥ 30; los grupos menores se informan como exploratorios.", "Continuo", ORANGE),
        ]
        for idx, (itit, ibody, iplazo, icol) in enumerate(indicadores):
            row = idx // 2
            col_i = idx % 2
            x = 4 + col_i * 47
            y = 48 - row * 34
            ax.add_patch(FancyBboxPatch((x, y), 44.5, 30, boxstyle="round,pad=0.5", facecolor=BG_PANEL, edgecolor=icol, linewidth=1.4))
            ax.text(x + 2.0, y + 23.5, itit, fontsize=12.2, fontweight="bold", color=COLOR_TEXTO.get(icol, icol))
            ax.text(x + 2.0, y + 19.0, f"Plazo: {iplazo}", fontsize=9.5, fontweight="bold", color=GRAY_MID)
            ax.text(x + 2.0, y + 15.0, envolver(ibody, 50), fontsize=10.5, color=GRAY_DARK, va="top", linespacing=1.42)
        guardar_diapo(pdf, f, ax, ("gob",))

        # Slide 14: Preguntas de Cierre y Discusión Estratégica (NUEVA SLIDE)
        f, ax = new_slide()
        header(ax, "Diálogo y Próximos Pasos • Curso 6 (Módulo 4)", "Preguntas de Cierre para el Comité de Dirección y Partes Interesadas", 14)
        preguntas = [
            ("1. Estrategia de Formación Digital", "¿Debe la Academia Digital condicionar su currículo a tecnologías masivas (SQL/Python) o incorporar módulos Cloud optativos asumiendo su prima salarial como hipótesis no garantizada?"),
            ("2. Política de Atracción de Talento Senior + Lead", "¿Está la Consultora dispuesta a segmentar sus bandas salariales entre contrataciones en Chile Local y posiciones remotas para competir con vacantes del segmento remoto sin país declarado?"),
            ("3. Liderazgo en Transparencia de Mercado", f"¿Cómo puede la organización impulsar que los empleadores publiquen información salarial verificable para reducir el {CIFRAS['gob_pct_sin_salario_valido']['str']} de ofertas de Get on Board sin un sueldo válido publicado?"),
        ]
        for idx, (ptit, pbody) in enumerate(preguntas):
            y = 66 - idx * 22
            ax.add_patch(FancyBboxPatch((4, y - 4), 92, 19, boxstyle="round,pad=0.5", facecolor=BG_PANEL, edgecolor=NAVY, linewidth=1.2))
            ax.text(6.5, y + 10.5, ptit, fontsize=13.0, fontweight="bold", color=BLUE)
            ax.text(6.5, y + 5.5, envolver(pbody, 92), fontsize=10.8, color=GRAY_DARK, va="top", linespacing=1.45)
        guardar_diapo(pdf, f, ax)

    shutil.copyfile(tmp_pdf, pdf_path)
    shutil.copyfile(tmp_pdf, DESC_DIR / "05_Presentacion_Ejecutiva_30min.pdf")
    return pdf_path


def generar_manifiesto_graficos() -> Path:
    """Genera 05_Fase_Compartir_Share/visualizaciones/manifiesto_graficos.json describiendo los 7 PNGs y og_image."""
    p_dss_tam = pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_anio_tamano.csv")
    p_dss_tot = pd.read_csv(RES_DIR / "resumen_p4_dss_eeuu_temporal.csv")
    
    # Construir series para Grafico 07
    g7_series = []
    pts_tot = []
    for _, r in p_dss_tot.iterrows():
        n_val = int(r["n"])
        pts_tot.append({
            "x": int(r["work_year"]),
            "y": float(r["mediana_usd"]),
            "n": n_val,
            "estilo": "exploratorio" if n_val < 30 else "normal",
        })
    g7_series.append({"nombre": "Total EE.UU.", "fuente": "Data Science Salaries", "puntos": pts_tot})

    for tam_val in ["Mediana (Medium)", "Grande (Large)", "Pequeña (Small)"]:
        sub_tam = p_dss_tam[p_dss_tam["tamano_es"] == tam_val]
        pts_tam = []
        for _, r in sub_tam.iterrows():
            n_val = int(r["n"])
            pts_tam.append({
                "x": int(r["work_year"]),
                "y": float(r["mediana_usd"]),
                "n": n_val,
                "estilo": "exploratorio" if n_val < 30 else "normal",
            })
        g7_series.append({"nombre": f"Empresas {tam_val}", "fuente": "Data Science Salaries", "puntos": pts_tam})

    # P1 series
    df_p1 = pd.read_csv(RES_DIR / "resumen_p1_tecnologias_gob_vs_so.csv")
    p1_pts_gob = [{"x": str(r["tecnologia"]), "n": int(r["gob_n_ofertas"]), "estilo": "exploratorio" if int(r["gob_n_ofertas"]) < 30 else "normal"} for _, r in df_p1.iterrows() if pd.notna(r["gob_n_ofertas"]) and int(r["gob_n_ofertas"]) >= 15]
    p1_pts_so = [{"x": str(r["tecnologia"]), "n": int(r["so_n_latam"]), "estilo": "exploratorio" if int(r["so_n_latam"]) < 30 else "normal"} for _, r in df_p1.iterrows()]

    # P2 series (Q11)
    df_q11 = pd.read_csv(RES_DIR / "resumen_q11_tecnologia_vs_salario.csv")
    q11_pts_gob = [{"x": str(r["tecnologia"]), "n": int(r["n"]), "estilo": "exploratorio" if int(r["n"]) < 30 else "normal"} for _, r in df_q11[df_q11["fuente"].str.startswith("Get on Board")].iterrows() if int(r["n"]) >= 15]
    q11_pts_so = [{"x": str(r["tecnologia"]), "n": int(r["n"]), "estilo": "exploratorio" if int(r["n"]) < 30 else "normal"} for _, r in df_q11[df_q11["fuente"].str.startswith("Stack Overflow")].iterrows()]

    # P3 mapa calor
    p3_pts = [{"x": str(r["tecnologia"]), "n": int(r["gob_n_ofertas"]), "estilo": "exploratorio" if int(r["gob_n_ofertas"]) < 30 else "normal"} for _, r in df_p1.iterrows() if pd.notna(r["gob_n_ofertas"]) and int(r["gob_n_ofertas"]) >= 15]

    # P4 bandas agrupadas
    df_p2_pub = pd.read_csv(RES_DIR / "resumen_pub_p2_gob_total.csv")
    p4_pts_gob = [{"x": str(r["seniority_nivel"]), "n": int(r["n"]), "estilo": "exploratorio" if int(r["n"]) < 30 else "normal"} for _, r in df_p2_pub.iterrows() if int(r["n"]) >= 15]
    df_so_exp = pd.read_csv(RES_DIR / "resumen_p2_salarios_experiencia.csv").query("fuente.str.startswith('Stack Overflow')", engine="python")
    p4_pts_so = [{"x": str(r["tramo_experiencia"]), "n": int(r["n"]), "estilo": "exploratorio" if int(r["n"]) < 30 else "normal"} for _, r in df_so_exp.iterrows()]

    # P5 modalidades
    df_mod = pd.read_csv(RES_DIR / "resumen_q12_modalidad_composicion_seniority.csv")
    p5_pts_gob = [{"x": str(r["modalidad_grupo"]), "n": int(r["n_salarios_validos"]), "estilo": "exploratorio" if int(r["n_salarios_validos"]) < 30 else "normal"} for _, r in df_mod.iterrows() if int(r["n_salarios_validos"]) >= 15]

    # P6 paises LatAm
    df_tlc = pd.read_csv(BASE_DIR / "descargas" / "Matriz_N30_19_Paises_LatAm.csv")
    p6_pts = [{"x": str(r["pais"]), "n": int(r["n_sal"]), "estilo": "exploratorio" if int(r["n_sal"]) < 30 else "normal"} for _, r in df_tlc.iterrows()]

    # og_image
    og_pts = [{"x": "SQL", "n": int(CIFRAS["gob_demanda_sql_n"]["val"]), "estilo": "normal"}, {"x": "Senior + Lead", "n": int(CIFRAS["pub_tot_senior_lead_n"]["val"]), "estilo": "normal"}]

    manifiesto = {
        "graficos": [
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/01_demanda_vs_adopcion_p1.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Demanda GOB", "fuente": "Get on Board 2026", "puntos": p1_pts_gob},
                    {"nombre": "Uso SO LatAm", "fuente": "Stack Overflow LatAm 2024", "puntos": p1_pts_so},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/02_matriz_volumen_vs_salario_q11.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Salarios GOB", "fuente": "Get on Board 2026", "puntos": q11_pts_gob},
                    {"nombre": "Salarios SO LatAm", "fuente": "Stack Overflow LatAm 2024", "puntos": q11_pts_so},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/03_mapa_calor_tecnologias_mercado.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Tecnologías GOB", "fuente": "Get on Board 2026", "puntos": p3_pts},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/04_bandas_salariales_experiencia_p2.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Bandas GOB", "fuente": "Get on Board 2026", "puntos": p4_pts_gob},
                    {"nombre": "Bandas SO LatAm", "fuente": "Stack Overflow LatAm 2024", "puntos": p4_pts_so},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/05_modalidades_vs_ine_y_causalidad_p3_q12.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Modalidades GOB", "fuente": "Get on Board 2026", "puntos": p5_pts_gob},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/06_paises_latam_y_tamano_empresa_p4.png",
                "usa_get_on_board": False,
                "series": [
                    {"nombre": "Países LatAm", "fuente": "Stack Overflow LatAm 2024", "puntos": p6_pts},
                ]
            },
            {
                "archivo": "05_Fase_Compartir_Share/visualizaciones/07_evolucion_dss_2020_2024_p4.png",
                "usa_get_on_board": False,
                "series": g7_series,
            },
            {
                "archivo": "og_image_1200x630.png",
                "usa_get_on_board": True,
                "series": [
                    {"nombre": "Métricas Portada", "fuente": "Get on Board 2026", "puntos": og_pts},
                ]
            },
            {
                "archivo": "portada_kaggle_1600x800.png",  # portada del dataset de Kaggle: solo títulos y fuentes, sin datos
                "usa_get_on_board": True,
                "series": []
            }
        ]
    }
    # fuentes de cada gráfico: las que nombra el propio PNG (no un texto tecleado aparte), con su enlace (regla R81)
    for g in manifiesto["graficos"]:
        claves = [c for c, *_ in FUENTES if c in FUENTES_PNG[Path(g["archivo"]).name]]
        g["fuentes"] = claves
        g["usa_get_on_board"] = "gob" in claves
        g["textos"] = TEXTOS_FIG.get(Path(g["archivo"]).name, [])
        g["marcas_eje"] = MARCAS_EJE.get(Path(g["archivo"]).name, [])
        # R130: qué obstáculos midió verificar_sin_solapes en el PNG y con qué resultado (barras, bigotes, líneas de
        # referencia, marcadores y etiquetas de serie); sin esa comprobación el pipeline no escribe el manifiesto
        if Path(g["archivo"]).name not in GEOMETRIA_FIG:
            raise RuntimeError(f"{g['archivo']}: no pasó por verificar_sin_solapes")
        g["comprobacion_geometrica"] = GEOMETRIA_FIG[Path(g["archivo"]).name]
        g["texto_fuente"] = renglon_texto(claves)  # R108: el mismo productor que docx, diapositivas y Kaggle
        if g["archivo"] in CAJAS_IMAGEN:
            g["cajas_texto"] = CAJAS_IMAGEN[g["archivo"]]  # R117: contraste de cada texto medido en la imagen
        for _t in g["textos"]:
            exigir_urls_seguras(_t, g["archivo"])
    man_path = VIZ_DIR / "manifiesto_graficos.json"
    with open(man_path, "w", encoding="utf-8") as f:
        volcar_json(manifiesto, f)
    return man_path


def main() -> None:
    viz_paths = [
        fig_01_demanda_vs_adopcion(),
        fig_02_matriz_volumen_vs_salario(),
        fig_03_mapa_calor_tecnologias(),
        fig_04_bandas_experiencia(),
        fig_05_modalidades_y_causalidad(),
        fig_06_latam_y_tamano_empresa(),
        fig_07_evolucion_dss_2020_2024(),
    ]
    og_img = generar_og_image()
    portada = generar_portada_kaggle()
    xlsx_path = exportar_excel_tableau()
    pdf_path = render_deck_ejecutivo_pdf(viz_paths)
    man_path = generar_manifiesto_graficos()

    summary = {
        "visualizaciones_png": [{"file": p.name, "bytes": p.stat().st_size} for p in viz_paths],
        "og_image": {"file": og_img.name, "bytes": og_img.stat().st_size},
        "portada_kaggle": {"file": portada.name, "bytes": portada.stat().st_size},
        "excel_tableau": {"file": xlsx_path.name, "bytes": xlsx_path.stat().st_size},
        "presentacion_pdf": {"file": pdf_path.name, "bytes": pdf_path.stat().st_size},
        "manifiesto_graficos": {"file": man_path.name, "bytes": man_path.stat().st_size},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
