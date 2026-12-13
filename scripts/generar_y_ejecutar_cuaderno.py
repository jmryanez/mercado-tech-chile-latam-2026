#!/usr/bin/env python3
"""Generador y ejecutor de cuaderno Jupyter reproducible desde plantillas JSON y celdas de código."""
from pathlib import Path
import json
import re
import os
import shutil
import subprocess
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell
from nbclient import NotebookClient
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from politica_publicacion import FUENTES, fuentes_en_texto, renglon_fuentes, renglon_texto  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent.parent
PLANTILLA_PATH = BASE_DIR / "scripts" / "plantillas" / "cuaderno_plantillas.json"
CIFRAS_PATH = BASE_DIR / "04_Fase_Analizar_Analyze" / "resumenes" / "cifras_oficiales.json"
NOTEBOOK_PATH = BASE_DIR / "06_Fase_Actuar_Act" / "kaggle_notebook_portafolio.ipynb"
DESCARGAS_PATH = BASE_DIR / "descargas" / "kaggle_notebook_portafolio.ipynb"

RX_MARCA = re.compile(r"\{\{\s*([A-Za-z0-9_.]+)\s*\}\}")


def miles(v) -> str:
    """Entero con punto de miles (formato del portafolio)."""
    return f"{int(v):,}".replace(",", ".")


def render_texto(texto: str, cifras: dict, prosa: bool = False) -> str:
    """prosa=True (celdas de texto): los enteros crudos (.val) de 4 o más cifras llevan punto de miles (regla R86)."""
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
                v = obj[campo]
                if prosa and campo == "val" and isinstance(v, (int, float)) and float(v).is_integer() and abs(v) >= 1000:
                    return miles(v)
                return str(v)
            raise ValueError(f"Clave {c} no tiene el campo '{campo}' (disponibles: {list(obj.keys())})")
        val_attr = getattr(obj, campo, None)
        if val_attr is not None:
            return str(val_attr)
        raise ValueError(f"Clave {c} no tiene atributo ni campo '{campo}'")

    res = RX_MARCA.sub(_rep, texto)
    if "{{" in res or "}}" in res:
        raise ValueError(f"Quedó marcador sin reemplazar en texto: {res[:120]}...")
    return res


# Ronda 25 (mejora 5): el renglón de fuentes de las celdas de texto es el mismo del README (renglon_fuentes, con el
# crédito y la licencia de cada fuente); antes el cuaderno usaba su propio detalle y Stack Overflow quedaba sin licencia.
# En las celdas de código, «[[fuentes:gob,so]]» se reemplaza por el renglón en texto plano del registro (renglon_texto).
RX_FUENTES_CODIGO = re.compile(r"\[\[fuentes:([a-z,]+)\]\]")


def fuentes_en_codigo(src: str) -> str:
    def _rep(m):
        claves = set(m.group(1).split(","))
        if not claves or not claves <= {c for c, *_ in FUENTES}:
            raise ValueError(f"Clave de fuente desconocida en el cuaderno: {m.group(0)}")
        return renglon_texto(claves)
    return RX_FUENTES_CODIGO.sub(_rep, src)


def escapar_montos(md: str) -> str:
    """Regla R95 (ronda 21): en Kaggle el «$» abre una fórmula matemática, y «$680.000 CLP / $701» se mostraba como
    fórmula. Kaggle ignora el escape «\\$», el «<span>$</span>» y la entidad «&#36;» (los convierte antes de buscar
    fórmulas), así que en las celdas de texto del cuaderno los montos se escriben con la moneda en palabras:
    «680.000 CLP», «701 USD» (los montos sin moneda escrita son todos en USD). Las fórmulas («$N \\ge 30$») no se tocan."""
    def _monto(m):
        moneda = m.group(3) or "USD"
        return f"{m.group(1)} {moneda}"
    return re.sub(r"\$(\d{1,3}(?:\.\d{3})*(?:,\d+)?)(\s*(USD|CLP)\b)?", _monto, md)


def con_fuentes(md: str) -> str:
    """Regla R81 en el cuaderno: toda celda de texto que nombre una fuente lleva su enlace. Si a alguna fuente nombrada
    le falta el enlace, se agrega al final una línea «Fuentes:» con todas las que nombra la celda (registro único)."""
    sin_urls = re.sub(r"\(https?://[^)]*\)|https?://\S+", " ", md)
    claves = fuentes_en_texto(sin_urls)
    faltan = [c for c, _, u, _, _ in FUENTES if c in claves and u.rstrip("/") not in md]
    if not faltan:
        return md
    return md.rstrip() + "\n\n*" + renglon_fuentes(claves, "md") + "*"


def build_notebook() -> nbformat.NotebookNode:
    nb = new_notebook()
    nb.metadata = {
        "language_info": {"name": "python", "version": "3.14.0"},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
    }
    with open(CIFRAS_PATH, "r", encoding="utf-8") as f:
        cifras = json.load(f)
    with open(PLANTILLA_PATH, "r", encoding="utf-8") as f:
        cell_templates = json.load(f)

    cells = []
    for item in cell_templates:
        cell_type = item.get("cell_type", "markdown")
        raw_src = item.get("source", "")
        if cell_type == "code":
            cells.append(new_code_cell(fuentes_en_codigo(render_texto(raw_src, cifras))))
        else:
            cells.append(new_markdown_cell(escapar_montos(con_fuentes(render_texto(raw_src, cifras, prosa=True)))))
    nb.cells = cells
    return nb


def main():
    print("Construyendo cuaderno Jupyter desde plantillas...")
    nb = build_notebook()

    print(f"Ejecutando cuaderno con NotebookClient en {BASE_DIR}...")
    # Con MPLBACKEND=Agg en el entorno, el kernel no muestra las figuras y el cuaderno salía sin ninguna (58 KB) sin
    # que el pipeline lo notara (auditoría externa, m12): el kernel corre con el backend propio de Jupyter.
    env_kernel = {k: v for k, v in os.environ.items() if k != "MPLBACKEND"}
    client = NotebookClient(nb, timeout=600, kernel_name="python3")
    client.execute(cwd=BASE_DIR, env=env_kernel)
    figuras = sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if "image/png" in o.get("data", {}))
    esperadas = sum(c.source.count("plt.show(") for c in nb.cells if c.cell_type == "code")
    if figuras < esperadas:
        print(f"ERROR: el cuaderno ejecutado tiene {figuras} figuras y su código muestra {esperadas}.")
        exit(1)

    print(f"Guardando cuaderno ejecutado en {NOTEBOOK_PATH}...")
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)

    print(f"Copiando cuaderno ejecutado a {DESCARGAS_PATH}...")
    shutil.copyfile(NOTEBOOK_PATH, DESCARGAS_PATH)

    res = subprocess.run(["cmp", NOTEBOOK_PATH, DESCARGAS_PATH], capture_output=True, text=True)
    if res.returncode == 0:
        print("Verificación cmp exitosa: ambas copias del cuaderno son idénticas byte por byte.")
    else:
        print("ERROR: Las copias del cuaderno difieren:", res.stderr)
        exit(1)


if __name__ == "__main__":
    main()
