"""Formato único de montos de dinero del portafolio (pesos o dólares, convención de Chile).

Todos los scripts que escriben un monto con "$" usan dinero(); ninguno arma el texto a mano (regla R38 del validador).
El signo va antes del "$": -$250, nunca $-250. Separador de miles ".", decimal ",".
El cuaderno de Kaggle no puede importar este archivo: su primera celda de código define una copia de dinero()
y el validador comprueba que ambas den el mismo resultado.
"""
from __future__ import annotations


def dinero(v, dec: int = 0) -> str:
    """Monto con signo delante del "$", miles con punto y decimales con coma: dinero(-250) == "-$250".
    Redondea la mitad hacia arriba (1337,5 → 1338 y 3012,5 → 3013), no al par, para que p75 − p25 cuadre con la amplitud."""
    from decimal import Decimal, ROUND_HALF_UP
    v = float(v)
    q = Decimal(repr(abs(v))).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)
    if dec == 0:
        n = int(q)
        cuerpo = f"{n:,}".replace(",", ".")
        cero = n == 0
    else:
        cuerpo = f"{q:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        cero = cuerpo.strip("0,.") == ""
    signo = "-" if v < 0 and not cero else ""
    return f"{signo}${cuerpo}"


def numero(v, dec: int = 0) -> str:
    """Número sin signo de moneda con el mismo redondeo y formato que dinero() (regla R98, ronda 22): ningún script
    formatea con «:.2f» ni con round() de Python, que redondean al par sobre el valor binario."""
    return dinero(v, dec).replace("$", "")


def redondear(obj, dec: int = 2):
    """Redondeo único del portafolio (regla R87, ronda 21): mitad hacia arriba sobre el valor decimal escrito, igual que
    dinero(). Sustituye a .round() de pandas, que redondea al par sobre el valor binario (3063,545 → 3063,54) y hacía que
    la misma mediana apareciera como 3063,54 en unas tablas y 3063,55 en otras. Acepta números, Series y DataFrames."""
    from decimal import Decimal, ROUND_HALF_UP
    import math

    def _uno(v):
        if v is None:
            return v
        try:
            f = float(v)
        except (TypeError, ValueError):
            return v
        if math.isnan(f) or math.isinf(f):
            return f
        q = Decimal(repr(f)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)
        return float(q)

    try:
        import pandas as pd
    except ImportError:  # pragma: no cover
        pd = None
    if pd is not None and isinstance(obj, pd.DataFrame):
        out = obj.copy()
        for c in out.columns:
            if pd.api.types.is_float_dtype(out[c]):
                out[c] = out[c].map(_uno).astype(float)
        return out
    try:
        import numpy as np
        if isinstance(obj, np.ndarray):
            return np.vectorize(_uno, otypes=[float])(obj) if obj.size else obj.astype(float)
    except ImportError:  # pragma: no cover
        pass
    if pd is not None and isinstance(obj, pd.Series):
        return obj.map(_uno).astype(float) if pd.api.types.is_numeric_dtype(obj) else obj
    return _uno(obj)
