#!/usr/bin/env python3
"""Descarga de las ofertas de Get on Board desde su API pública (Fase 2: Preparar).

Así se obtuvo el archivo crudo del estudio, GetOnBoard_OfertasTech_2026_20261110_v01_raw.json (corte 2026-11-10):
las ofertas publicadas de 9 categorías tech, en inglés, sin repetir ofertas. Ese archivo no se publica, porque los
términos de la API pública de Get on Board (https://www.getonbrd.com/about/tos) no permiten ofrecer sus ofertas
como dataset; se conserva fuera del repositorio y su huella SHA-256 está en DATA_LICENSES.md.

Uso (no es parte del pipeline):
    python3 02_Fase_Preparar_Prepare/scripts/02_descargar_getonboard.py

Escribe un archivo nuevo con la fecha del día en datos_crudos_raw/ y nunca reemplaza uno que ya existe. Trae las
ofertas vigentes el día en que se ejecuta, así que no reproduce el corte del estudio. Respeta los límites de la API:
una consulta por segundo y se detiene ante cualquier respuesta de error.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

API = "https://www.getonbrd.com/api/v0/categories/{categoria}/jobs"
# Las 9 categorías del estudio, con el identificador que guarda el archivo crudo en extracted_category_id
CATEGORIAS = [
    "programming",
    "data-science-analytics",
    "sysadmin-devops-qa",
    "innovation-agile",
    "machine-learning-ai",
    "design-ux",
    "technical-support",
    "cybersecurity",
    "mobile-developer",
]
POR_PAGINA = 100
PAUSA_SEGUNDOS = 1
DESTINO = Path(__file__).resolve().parents[1] / "datos_crudos_raw"


def consultar(categoria: str, pagina: int) -> dict:
    parametros = urllib.parse.urlencode({"per_page": POR_PAGINA, "page": pagina, "lang": "en"})
    url = API.format(categoria=categoria) + "?" + parametros
    pedido = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "portafolio-google-data-analytics"})
    with urllib.request.urlopen(pedido, timeout=60) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


def descargar() -> list[dict]:
    ofertas: list[dict] = []
    vistas: set[str] = set()
    for categoria in CATEGORIAS:
        pagina, total = 1, 1
        while pagina <= total:
            datos = consultar(categoria, pagina)
            total = int(datos.get("meta", {}).get("total_pages") or 0)
            for oferta in datos.get("data", []):
                if oferta.get("id") not in vistas:
                    vistas.add(oferta["id"])
                    oferta["extracted_category_id"] = categoria
                    ofertas.append(oferta)
            print(f"{categoria}: página {pagina} de {total}, {len(ofertas)} ofertas únicas acumuladas")
            pagina += 1
            time.sleep(PAUSA_SEGUNDOS)
    return ofertas


def main() -> int:
    salida = DESTINO / f"GetOnBoard_OfertasTech_{date.today():%Y%m%d}_v01_raw.json"
    if salida.exists():
        print(f"Ya existe {salida.name}; no se reemplaza.")
        return 1
    ofertas = descargar()
    DESTINO.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(ofertas, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(ofertas)} ofertas guardadas en {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
