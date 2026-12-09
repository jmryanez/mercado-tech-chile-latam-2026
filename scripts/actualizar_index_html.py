#!/usr/bin/env python3
"""Actualizador de index.html a partir de su plantilla con marcadores."""
from pathlib import Path
import json
import re
import sys

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
from politica_publicacion import FUENTES, CREDITO_FUENTE, SEP_URLS, fuentes_en_texto  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PLANTILLA = ROOT / "scripts" / "plantillas" / "index.html"
SALIDA = ROOT / "index.html"
CIFRAS = ROOT / "04_Fase_Analizar_Analyze" / "resumenes" / "cifras_oficiales.json"

RX_MARCA = re.compile(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}")


def render_texto(texto: str, cifras: dict) -> str:
    def _rep(m):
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


# Regla R81 (ronda 21): cada bloque del sitio que use datos de una fuente lleva el enlace de esa fuente. El renglón de
# fuentes de cada bloque no se escribe a mano: el marcador <p class="vis-fuente" data-fuentes-auto></p> se llena con
# las fuentes que nombra el propio bloque (registro único de scripts/politica_publicacion.py).
MARCA_FUENTES = '<p class="vis-fuente" data-fuentes-auto></p>'
# Ronda 25 (bloqueante B1): en las pestañas del explorador, las filas las dibuja el JavaScript desde
# explorador_datasets.json; el marcador dice de qué tabla salen (data-fuentes-datos) y su renglón suma las fuentes de
# la columna fuente_url de esas filas (p. ej. el Banco Central en las columnas en CLP).
RX_MARCA_FUENTES = re.compile(r'<p class="vis-fuente" data-fuentes-auto(?: data-fuentes-datos="(\w+)")?></p>')
EXPLORADOR = ROOT / "explorador_datasets.json"
UNIDADES = ("vis-card", "explorer-tab-pane", "pillar-card", "phase-card", "hero", "stats-strip", "hub-section", "rec-card")
DETALLE = {c: f" ({v})" for c, v in CREDITO_FUENTE.items() if v}  # ronda 24: el mismo crédito que en todas las piezas


def unidad_de(tag):
    u = tag.find_parent(lambda x: x.name and any(c in UNIDADES for c in (x.get("class") or [])))
    return u or tag.find_parent("section")


def texto_de_unidad(unidad) -> str:
    copia = BeautifulSoup(str(unidad), "html.parser")
    for s in copia(["script", "style"]):
        s.decompose()
    return re.sub(r"https?://\S+", " ", copia.get_text(" "))


def renglon_fuentes(claves) -> str:
    partes = [f'<a href="{u}" target="_blank" rel="noopener noreferrer">{n}</a>{DETALLE.get(c, "")}'
              for c, n, u, _, _ in FUENTES if c in claves]
    return "Fuentes: " + " • ".join(partes) + "."


MANIFIESTO = ROOT / "05_Fase_Compartir_Share" / "visualizaciones" / "manifiesto_graficos.json"


def fuentes_de_unidad(unidad) -> list:
    """Fuentes que nombra el texto del bloque más las de los gráficos que muestra (manifiesto de gráficos)."""
    claves = set(fuentes_en_texto(texto_de_unidad(unidad)))
    graficos = {g["archivo"]: g["fuentes"] for g in json.loads(MANIFIESTO.read_text(encoding="utf-8"))["graficos"]}
    for img in unidad.find_all("img"):
        claves |= set(graficos.get(img.get("src", "").split("?")[0], []))
    return [c for c, *_ in FUENTES if c in claves]


def fuentes_de_filas(tabla: str) -> set:
    """Claves de las fuentes cuyos enlaces trae la columna fuente_url de las filas de una tabla del explorador."""
    filas = json.loads(EXPLORADOR.read_text(encoding="utf-8")).get(tabla)
    if not filas:
        raise ValueError(f"explorador_datasets.json no trae filas en «{tabla}»")
    urls = {u.strip() for f in filas for u in str(f.get("fuente_url") or "").split(SEP_URLS) if u.strip()}
    if not urls:
        raise ValueError(f"las filas de «{tabla}» no traen fuente_url")
    claves = {c for c, _, u, _, _ in FUENTES if u in urls}
    if len(claves) != len(urls):
        raise ValueError(f"«{tabla}» trae enlaces fuera del registro de fuentes: {sorted(urls)}")
    return claves


def llenar_fuentes(html: str) -> str:
    sopa = BeautifulSoup(html, "html.parser")
    marcas = sopa.select("p.vis-fuente[data-fuentes-auto]")
    if len(marcas) != len(RX_MARCA_FUENTES.findall(html)):
        raise ValueError("Marcadores de fuentes mal escritos en la plantilla")
    renglones = []
    for m in marcas:
        claves = set(fuentes_de_unidad(unidad_de(m)))
        if m.get("data-fuentes-datos"):
            claves |= fuentes_de_filas(m["data-fuentes-datos"])
        claves = [c for c, *_ in FUENTES if c in claves]
        if not claves:
            raise ValueError("Un marcador de fuentes está en un bloque que no nombra ninguna fuente")
        renglones.append(f'<p class="vis-fuente">{renglon_fuentes(claves)}</p>')
    it = iter(renglones)
    return RX_MARCA_FUENTES.sub(lambda _m: next(it), html)


def main():
    if not PLANTILLA.exists():
        raise FileNotFoundError(f"No existe la plantilla en {PLANTILLA}")
    if not CIFRAS.exists():
        raise FileNotFoundError(f"No existe {CIFRAS}")
    with open(CIFRAS, "r", encoding="utf-8") as f:
        cifras = json.load(f)
    with open(PLANTILLA, "r", encoding="utf-8") as f:
        plantilla_texto = f.read()

    resultado = llenar_fuentes(render_texto(plantilla_texto, cifras))
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(resultado)
    print(f"[OK] index.html renderizado exitosamente desde plantilla.")


if __name__ == "__main__":
    main()
