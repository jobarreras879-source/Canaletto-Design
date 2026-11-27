# -*- coding: utf-8 -*-
"""Utilidades compartidas: meses, normalizacion de texto, horas, fechas y color."""
import datetime
import re
import unicodedata

MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']


# ---------------------------------------------------------------------------
# Texto
# ---------------------------------------------------------------------------
def sin_acentos(s):
    s = unicodedata.normalize('NFKD', str(s or ''))
    return ''.join(c for c in s if not unicodedata.combining(c))


def norm(s):
    """Clave de comparacion: sin espacios repetidos (incluye \\xa0 y tabs), minusculas."""
    return ' '.join(str(s or '').replace('\xa0', ' ').split()).lower()


def clave(s):
    """Clave para encabezados y tipos de evento: sin acentos, minusculas, sin espacios extra."""
    return norm(sin_acentos(s))


def vacio(v):
    return v is None or str(v).strip() in ('', '-', 'None', '—')


# ---------------------------------------------------------------------------
# Meses
# ---------------------------------------------------------------------------
def mes_nombre(m):
    return MESES[m - 1]


def mes_titulo(m):
    return MESES[m - 1].capitalize()


ABREV_MES = {'enero': 'Ene', 'febrero': 'Feb', 'marzo': 'Mar', 'abril': 'Abr', 'mayo': 'May', 'junio': 'Jun',
             'julio': 'Jul', 'agosto': 'Ago', 'septiembre': 'Sep', 'octubre': 'Oct', 'noviembre': 'Nov',
             'diciembre': 'Dic'}


def nombre_hoja(base, mes):
    """Nombre de hoja con el mes, sin pasar de 31 caracteres: Excel no abre libros con nombres mas largos
    ("Detalle Finalizaciones Septiembre" tiene 33). Si no cabe, abrevia el mes."""
    nombre = '%s %s' % (base, mes)
    if len(nombre) > 31:
        nombre = '%s %s' % (base, ABREV_MES.get(sin_acentos(str(mes)).lower(), str(mes)[:3]))
    return nombre[:31]


def parse_mes(txt, hoy=None):
    """'agosto' | 'agosto 2026' | '2026-08' | '8' -> (anio, mes).

    Sin anio explicito se toma el ultimo mes con ese nombre que ya empezo
    (en enero, 'diciembre' es el del anio anterior)."""
    hoy = hoy or datetime.date.today()
    s = clave(txt)
    m = re.match(r'^(\d{4})[-/](\d{1,2})$', s)
    if m:
        return int(m.group(1)), int(m.group(2))
    anio = None
    m = re.search(r'(\d{4})', s)
    if m:
        anio = int(m.group(1))
        s = s.replace(m.group(1), '').strip()
    if s.isdigit():
        mes = int(s)
    else:
        s = s.replace('setiembre', 'septiembre')
        cands = [i + 1 for i, n in enumerate(MESES) if n.startswith(s[:3])]
        if not s or not cands:
            raise ValueError('No reconozco el mes "%s"' % txt)
        mes = cands[0]
    if not 1 <= mes <= 12:
        raise ValueError('Mes fuera de rango: %s' % txt)
    if anio is None:
        anio = hoy.year if mes <= hoy.month else hoy.year - 1
    return anio, mes


def mes_anterior(anio, mes):
    return (anio - 1, 12) if mes == 1 else (anio, mes - 1)


def en_mes(d, anio, mes):
    return isinstance(d, datetime.datetime) and d.year == anio and d.month == mes


# ---------------------------------------------------------------------------
# Horas y fechas
# ---------------------------------------------------------------------------
def a_horas(t):
    """'2h 48m 57s' -> 2.8158 ; '9m 45s' -> 0.1625 ; '1d 2h' -> 26 ; '-' -> 0."""
    if isinstance(t, (int, float)):
        return float(t) / 3600.0     # columna 'Seconds'
    s = str(t or '').strip()
    if vacio(s):
        return 0.0

    def g(p):
        m = re.search(p, s)
        return int(m.group(1)) if m else 0
    return (g(r'(\d+)\s*d') * 24 + g(r'(\d+)\s*h') + g(r'(\d+)\s*m(?!s)') / 60.0
            + g(r'(\d+)\s*s') / 3600.0)


def hm(h):
    """2.5 -> '2h 30m'."""
    tot = int(round((h or 0) * 60))
    return '%dh %02dm' % (tot // 60, tot % 60)


_FORMATOS_FECHA = ('%d/%m/%Y, %H:%M:%S', '%d/%m/%Y, %H:%M', '%d/%m/%Y %H:%M:%S',
                   '%d/%m/%Y %H:%M', '%d/%m/%Y, %I:%M %p', '%d/%m/%Y, %I:%M:%S %p',
                   '%d/%m/%Y %I:%M %p', '%d/%m/%Y', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d')


def parse_fecha(v):
    if isinstance(v, datetime.datetime):
        return v
    if isinstance(v, datetime.date):
        return datetime.datetime(v.year, v.month, v.day)
    s = str(v or '').strip()
    if vacio(s):
        return None
    # Algunos portales exportan en formato de 12 horas: '31/08/2026, 11:58 PM' o '11:58 p. m.'
    s = re.sub(r'\s*a\.?\s*m\.?$', ' AM', s, flags=re.I)
    s = re.sub(r'\s*p\.?\s*m\.?$', ' PM', s, flags=re.I)
    for f in _FORMATOS_FECHA:
        try:
            return datetime.datetime.strptime(s, f)
        except ValueError:
            pass
    return None


# ---------------------------------------------------------------------------
# Numeros
# ---------------------------------------------------------------------------
def num(v, dec=0):
    """Formato de miles con coma y decimales con punto (el que usan los decks actuales)."""
    if v is None:
        return '—'
    if dec == 0:
        return '{:,.0f}'.format(v)
    return '{:,.{d}f}'.format(v, d=dec)


def pct(v, dec=1):
    return '—' if v is None else ('{:.{d}f}%'.format(v * 100, d=dec))


def variacion(actual, anterior):
    if actual is None or anterior in (None, 0):
        return None
    return (actual - anterior) / float(anterior)


# ---------------------------------------------------------------------------
# Color
# ---------------------------------------------------------------------------
def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return '%02X%02X%02X' % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def mezcla(c1, c2, t):
    """t=0 -> c1 ; t=1 -> c2."""
    a, b = hex_rgb(c1), hex_rgb(c2)
    return rgb_hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def luminancia(h):
    def canal(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = hex_rgb(h)
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def tinta_sobre(fondo, oscuro='1E1E1E'):
    """Blanco u oscuro, el que mas contraste tenga sobre el relleno."""
    return 'FFFFFF' if contraste('FFFFFF', fondo) >= contraste(oscuro, fondo) else oscuro


def tinta_icono(fondo, oscuro='1E1E1E'):
    """Para glifos (no texto) basta 3:1: se prefiere blanco, que se ve mas limpio."""
    return 'FFFFFF' if contraste('FFFFFF', fondo) >= 3.0 else oscuro


def oscurecer_hasta(color, fondo='FFFFFF', minimo=4.5):
    """Oscurece `color` hasta que alcance el contraste minimo sobre `fondo` (para texto)."""
    c = color
    for i in range(1, 21):
        if contraste(c, fondo) >= minimo:
            return c
        c = mezcla(color, '000000', i * 0.05)
    return c
