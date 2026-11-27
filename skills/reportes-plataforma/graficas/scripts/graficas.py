# -*- coding: utf-8 -*-
"""Gráficas nativas de PowerPoint para los reportes de plataforma (python-pptx).

Cada gráfica se dibuja con formas editables (nada de imágenes pegadas), queda agrupada para moverla
como una pieza y toma los colores de la marca del cliente a través de una paleta. Las medidas van en
pulgadas sobre la diapositiva de 10 x 5.625 in; los tamaños de letra, en puntos.

Diseño tomado de las referencias de `graficas/referencias/` (paquetes de infografías, ECharts, galerías
de Python, D3, shadcn, Nivo y ApexCharts) y pasado por las reglas de la skill `dataviz` y de `impeccable`:
marcas finas, extremo del dato redondeado y base recta, rejilla en línea fina sólida, texto en tinta y
nunca en el color del dato, un solo eje, color por la función del dato y nada de adornos.

Uso:
    import sys; sys.path.insert(0, r'<skill>\\graficas\\scripts')
    from graficas import Graficas, paleta
    g = Graficas(paleta('0E7C86', acento='F2A33A'), fuente='Segoe UI', fuente_cifras='Segoe UI Semibold')
    g.columnas(diapositiva, 0.6, 1.3, 4.2, 3.0, ['may', 'jun', 'jul'], [212, 298, 402], resaltar=-1)

El catálogo (qué gráfica va con cada dato y cuándo no usarla) está en `graficas/catalogo.md`.
"""
import calendar
import math
import os

from lxml import etree
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# ----------------------------------------------------------------------------- color

def _hex(c):
    c = str(c).lstrip('#').upper()
    if len(c) != 6:
        raise ValueError('Color inválido: %r (usa RRGGBB)' % c)
    return c


def _rgb01(c):
    c = _hex(c)
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _lin(u):
    return u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4


def _delin(u):
    u = min(1.0, max(0.0, u))
    return 12.92 * u if u <= 0.0031308 else 1.055 * (u ** (1 / 2.4)) - 0.055


def oklab(c):
    r, g, b = (_lin(u) for u in _rgb01(c))
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def _oklab_lineal(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def _en_gamut(t, eps=1e-5):
    return all(-eps <= u <= 1 + eps for u in t)


def oklch_hex(L, C, h):
    """OKLCH a hex; si el color no cabe en sRGB, baja el croma hasta que quepa (conserva tono y luz)."""
    lin = _oklab_lineal(L, C * math.cos(h), C * math.sin(h))
    if not _en_gamut(lin):
        lo, hi = 0.0, C
        for _ in range(28):
            mid = (lo + hi) / 2
            if _en_gamut(_oklab_lineal(L, mid * math.cos(h), mid * math.sin(h))):
                lo = mid
            else:
                hi = mid
        lin = _oklab_lineal(L, lo * math.cos(h), lo * math.sin(h))
    return ''.join('%02X' % int(round(_delin(u) * 255)) for u in lin)


def mezclar(c1, c2, t):
    """Mezcla en OKLab: t=0 da c1 y t=1 da c2. Conserva mejor el tono que mezclar en RGB."""
    a, b = oklab(c1), oklab(c2)
    L, x, y = (a[i] + (b[i] - a[i]) * t for i in range(3))
    return oklch_hex(L, math.hypot(x, y), math.atan2(y, x))


def luminancia(c):
    r, g, b = (_lin(u) for u in _rgb01(c))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(c1, c2):
    """Razón de contraste WCAG (texto pequeño pide 4.5 y texto grande, 3)."""
    l1, l2 = sorted((luminancia(c1), luminancia(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def _tono(c):
    _, a, b = oklab(c)
    return math.atan2(b, a)


def _tinta_con_contraste(L, h, fondo, minimo, oscuro_fondo):
    """Gris tintado con el tono de la marca que cumple el contraste pedido sobre el fondo."""
    paso = 0.02 if oscuro_fondo else -0.02
    for _ in range(40):
        c = oklch_hex(L, 0.018, h)
        if contraste(c, fondo) >= minimo:
            return c
        L = min(0.99, max(0.05, L + paso))
    return 'FFFFFF' if oscuro_fondo else '111111'


def paleta(primario, acento=None, fondo='FFFFFF', tinta=None, extra=(), positivo=None, negativo=None):
    """Tokens de color de una marca para las gráficas.

    primario: color principal de la marca (barras, líneas, el dato que importa).
    acento: segundo color de la marca (segunda serie). extra: más colores de serie, ya validados.
    fondo: color de la superficie donde va la gráfica (blanco, crema, carbón...).
    tinta: color del texto principal; si no se da, se calcula un gris oscuro tintado con la marca.

    Las categorías van en orden fijo (primario, acento, extra...). Nunca se inventan colores de más:
    si una gráfica pide más series de las que hay, se agrupan en "Otros" o se separan en varias gráficas.
    Valida la combinación con el validador de la skill dataviz antes de entregar (ver catalogo.md).
    """
    primario, fondo = _hex(primario), _hex(fondo)
    oscuro_fondo = luminancia(fondo) < 0.2
    h = _tono(primario)
    negro = '000000' if not oscuro_fondo else 'FFFFFF'
    t_ink = _hex(tinta) if tinta else _tinta_con_contraste(0.27 if not oscuro_fondo else 0.95, h, fondo, 10, oscuro_fondo)
    p = {
        'fondo': fondo,
        'oscuro_fondo': oscuro_fondo,
        'primario': primario,
        'acento': _hex(acento) if acento else None,
        # pasos del mismo tono hacia el fondo (pista de medidores, rellenos suaves) y hacia lo oscuro
        'medio': mezclar(primario, fondo, 0.42),
        'suave': mezclar(primario, fondo, 0.70),
        'pista': mezclar(primario, fondo, 0.86),
        'oscuro': mezclar(primario, negro, 0.32),
        # neutros: de-énfasis (el resto cuando se resalta uno), rejilla en línea fina y tintas
        'gris': oklch_hex(0.80 if not oscuro_fondo else 0.45, 0.010, h),
        'rejilla': oklch_hex((oklab(fondo)[0] - 0.085) if not oscuro_fondo else (oklab(fondo)[0] + 0.10), 0.006, h),
        'tinta': t_ink,
        'tinta2': _tinta_con_contraste(0.45 if not oscuro_fondo else 0.80, h, fondo, 6.0, oscuro_fondo),
        'tinta3': _tinta_con_contraste(0.56 if not oscuro_fondo else 0.70, h, fondo, 4.5, oscuro_fondo),
        # estado: solo para variaciones buenas o malas, siempre con flecha y texto, nunca solo color
        'positivo': _hex(positivo) if positivo else ('157A4E' if not oscuro_fondo else '5FD39A'),
        'negativo': _hex(negativo) if negativo else ('B4321F' if not oscuro_fondo else 'FF8A7A'),
    }
    p['serie'] = [primario] + ([p['acento']] if p['acento'] else []) + [_hex(c) for c in extra]
    return p


def ordinal(p, n):
    """n pasos del mismo tono para categorías con orden (embudo, estados): del más fuerte al más suave."""
    if n == 1:
        return [p['primario']]
    return [p['primario'] if i == 0 else mezclar(p['primario'], p['fondo'], 0.68 * i / (n - 1)) for i in range(n)]


def secuencial(p, k=6):
    """k clases de un solo tono, de claro a oscuro, para mapas de calor y calendarios."""
    out = []
    for i in range(k):
        t = 0.90 - 1.20 * i / (k - 1)          # de 0.90 (casi fondo) a -0.30 (más oscuro que el primario)
        out.append(mezclar(p['primario'], p['fondo'], t) if t >= 0 else mezclar(p['primario'], '000000' if not p['oscuro_fondo'] else 'FFFFFF', -t))
    return out


def sobre(color, p):
    """Texto encima de un relleno: blanco o casi negro, el que tenga más contraste."""
    oscuro = '15191A'
    return 'FFFFFF' if contraste('FFFFFF', color) >= contraste(oscuro, color) else oscuro


# ----------------------------------------------------------------------------- texto

_ARCHIVOS = {
    ('segoe ui', False): 'segoeui.ttf', ('segoe ui', True): 'segoeuib.ttf',
    ('segoe ui semibold', False): 'seguisb.ttf', ('segoe ui semibold', True): 'segoeuib.ttf',
    ('segoe ui light', False): 'segoeuil.ttf', ('segoe ui semilight', False): 'segoeuisl.ttf',
    ('segoe ui black', False): 'seguibl.ttf', ('segoe ui bold', False): 'segoeuib.ttf',
    ('century gothic', False): 'GOTHIC.TTF', ('century gothic', True): 'GOTHICB.TTF',
    ('calibri', False): 'calibri.ttf', ('calibri', True): 'calibrib.ttf', ('calibri light', False): 'calibril.ttf',
    ('arial', False): 'arial.ttf', ('arial', True): 'arialbd.ttf',
    ('tahoma', False): 'tahoma.ttf', ('tahoma', True): 'tahomabd.ttf',
    ('verdana', False): 'verdana.ttf', ('verdana', True): 'verdanab.ttf',
    ('trebuchet ms', False): 'trebuc.ttf', ('trebuchet ms', True): 'trebucbd.ttf',
    ('consolas', False): 'consola.ttf', ('georgia', False): 'georgia.ttf',
    ('franklin gothic medium', False): 'framd.ttf', ('franklin gothic book', False): 'frabk.ttf',
}
_CACHE_FUENTES = {}


def _fuente_pil(fuente, negrita):
    clave = (fuente.lower(), bool(negrita))
    if clave in _CACHE_FUENTES:
        return _CACHE_FUENTES[clave]
    f = None
    archivo = _ARCHIVOS.get(clave) or _ARCHIVOS.get((fuente.lower(), False))
    if archivo:
        try:
            from PIL import ImageFont
            f = ImageFont.truetype(os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', archivo), 200)
        except Exception:
            f = None
    _CACHE_FUENTES[clave] = f
    return f


def ancho_texto(txt, size, fuente='Segoe UI', negrita=False):
    """Ancho aproximado en pulgadas con la fuente real de Windows (4% de holgura por el render)."""
    f = _fuente_pil(fuente, negrita)
    if f is None:
        return len(txt) * size * 0.54 / 72.0
    return f.getlength(txt) * size / 200.0 / 72.0 * 1.04


def recortar(txt, ancho, size, fuente='Segoe UI', negrita=False):
    """Recorta con "…" lo que no cabe en el ancho dado. Nunca deja que el texto se salga de su caja."""
    txt = str(txt)
    if ancho_texto(txt, size, fuente, negrita) <= ancho + 1e-6:
        return txt
    lo, hi = 0, len(txt)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ancho_texto(txt[:mid].rstrip() + '…', size, fuente, negrita) <= ancho:
            lo = mid
        else:
            hi = mid - 1
    return (txt[:lo].rstrip() + '…') if lo else '…'


def num(v, dec=0):
    """1224 -> '1,224' (miles con coma, como en los reportes)."""
    return f'{v:,.{dec}f}'


def pct(r, dec=0):
    """0.63 -> '63%'."""
    return f'{r * 100:.{dec}f}%'


# ----------------------------------------------------------------------------- formas

def _sin_sombra(sh):
    try:
        sh.shadow.inherit = False
    except Exception:
        pass


def _relleno(sh, color, alfa=None):
    if color is None:
        sh.fill.background()
        return
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(_hex(color))
    if alfa is not None and alfa < 1:
        el = sh.fill._xPr.find(qn('a:solidFill')).find(qn('a:srgbClr'))
        etree.SubElement(el, qn('a:alpha')).set('val', str(int(round(alfa * 100000))))


def _trazo(sh, color=None, grosor=0.75, cap=None, redondo=False):
    if color is None:
        sh.line.fill.background()
        return
    sh.line.color.rgb = RGBColor.from_string(_hex(color))
    sh.line.width = Pt(grosor)
    ln = sh.line._get_or_add_ln()
    if cap:
        ln.set('cap', cap)
    if redondo:
        etree.SubElement(ln, qn('a:round'))


def _forma(shapes, tipo, x, y, w, h, color=None, alfa=None, linea=None, grosor=0.75, rot=None, adj=None):
    sh = shapes.add_shape(tipo, Inches(x), Inches(y), Inches(max(w, 0.001)), Inches(max(h, 0.001)))
    _sin_sombra(sh)
    if adj:
        for i, v in enumerate(adj):
            sh.adjustments[i] = v
    if rot:
        sh.rotation = rot
    _relleno(sh, color, alfa)
    _trazo(sh, linea, grosor)
    return sh


def _rect(shapes, x, y, w, h, color, radio=0.0, alfa=None):
    if radio > 0 and min(w, h) > 0:
        return _forma(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, color, alfa,
                      adj=[min(0.5, radio / min(w, h))])
    return _forma(shapes, MSO_SHAPE.RECTANGLE, x, y, w, h, color, alfa)


def _circulo(shapes, cx, cy, d, color, anillo=None, grosor_anillo=1.5):
    return _forma(shapes, MSO_SHAPE.OVAL, cx - d / 2, cy - d / 2, d, d, color, linea=anillo, grosor=grosor_anillo)


def _filete(shapes, x1, y1, x2, y2, color, grosor=0.75):
    """Línea fina horizontal o vertical dibujada como rectángulo (el conector toma la sombra del tema)."""
    g = grosor / 72.0
    if abs(y1 - y2) < 1e-9:
        return _forma(shapes, MSO_SHAPE.RECTANGLE, min(x1, x2), y1 - g / 2, abs(x2 - x1), g, color)
    return _forma(shapes, MSO_SHAPE.RECTANGLE, x1 - g / 2, min(y1, y2), g, abs(y2 - y1), color)


def _columna(shapes, x, y_base, w, h, color, radio=0.045):
    """Columna que crece desde la base: extremo del dato redondeado, base recta."""
    if h <= 0.0005:
        return None
    r = min(radio, min(w, h) / 2)
    return _forma(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x, y_base - h, w, h, color,
                  adj=[r / min(w, h), 0.0])


def _barra(shapes, x0, y, largo, grosor, color, radio=0.045, alfa=None):
    """Barra horizontal desde la base (izquierda): extremo derecho redondeado, base recta."""
    if largo <= 0.0005:
        return None
    r = min(radio, min(largo, grosor) / 2)
    cx, cy = x0 + largo / 2, y + grosor / 2
    return _forma(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, cx - grosor / 2, cy - largo / 2, grosor, largo,
                  color, alfa, rot=90, adj=[r / min(largo, grosor), 0.0])


def _barra_izq(shapes, x_base, y, largo, grosor, color, radio=0.045):
    """Barra horizontal que crece hacia la izquierda desde x_base: extremo izquierdo redondeado."""
    if largo <= 0.0005:
        return None
    r = min(radio, min(largo, grosor) / 2)
    cx, cy = x_base - largo / 2, y + grosor / 2
    return _forma(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, cx - grosor / 2, cy - largo / 2, grosor, largo,
                  color, rot=270, adj=[r / min(largo, grosor), 0.0])


def _columna_abajo(shapes, x, y_base, w, h, color, radio=0.045):
    """Columna que crece hacia abajo desde la base (valores negativos): extremo inferior redondeado."""
    if h <= 0.0005:
        return None
    r = min(radio, min(w, h) / 2)
    return _forma(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x, y_base, w, h, color, rot=180,
                  adj=[r / min(w, h), 0.0])


def con_signo(v, dec=0):
    """+12 / −8 (signo menos tipográfico) para variaciones."""
    if v > 0:
        return '+' + num(v, dec)
    if v < 0:
        return '−' + num(abs(v), dec)
    return num(0, dec)


def _separar(posiciones, minimo):
    """Reparte etiquetas verticales para que no se encimen, moviéndolas lo menos posible."""
    orden = sorted(range(len(posiciones)), key=lambda i: posiciones[i])
    pos = [posiciones[i] for i in orden]
    for _ in range(60):
        movido = False
        for k in range(1, len(pos)):
            if pos[k] - pos[k - 1] < minimo:
                falta = (minimo - (pos[k] - pos[k - 1])) / 2
                pos[k - 1] -= falta
                pos[k] += falta
                movido = True
        if not movido:
            break
    out = [0.0] * len(pos)
    for k, i in enumerate(orden):
        out[i] = pos[k]
    return out


def _arco(shapes, cx, cy, r, ang_ini, ang_fin, grosor, color, cap='rnd'):
    """Trazo de arco centrado en (cx, cy) con radio r (al eje del trazo). Ángulos en grados, 0 = las 3 y
    en sentido horario, como los cuenta PowerPoint. El trazo va de ang_ini a ang_fin."""
    d = 2 * r
    sh = shapes.add_shape(MSO_SHAPE.ARC, Inches(cx - r), Inches(cy - r), Inches(d), Inches(d))
    _sin_sombra(sh)
    sh.adjustments[0] = (ang_ini % 360) * 0.6          # python-pptx guarda 60000 por grado / 100000
    sh.adjustments[1] = (ang_fin % 360) * 0.6
    sh.fill.background()
    _trazo(sh, color, grosor * 72.0, cap=cap)
    return sh


def _aro(shapes, cx, cy, r, grosor, color):
    """Anillo completo (círculo sin relleno con trazo grueso)."""
    sh = shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - r), Inches(cy - r), Inches(2 * r), Inches(2 * r))
    _sin_sombra(sh)
    sh.fill.background()
    _trazo(sh, color, grosor * 72.0)
    return sh


def _poligono(shapes, puntos, color=None, alfa=None, linea=None, grosor=0.75, cerrar=True, cap=None, redondo=False):
    pts = [(int(Inches(px)), int(Inches(py))) for px, py in puntos]
    b = shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
    b.add_line_segments(pts[1:], close=cerrar)
    sh = b.convert_to_shape()
    _sin_sombra(sh)
    _relleno(sh, color, alfa)
    _trazo(sh, linea, grosor, cap=cap, redondo=redondo)
    return sh


def _degradado_vertical(sh, color, alfa_arriba, alfa_abajo):
    """Relleno de lavado: el color de la serie muy transparente arriba y casi nada en la base."""
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(_hex(color))
    sppr = sh._element.spPr
    solido = sppr.find(qn('a:solidFill'))
    grad = etree.Element(qn('a:gradFill'))
    grad.set('rotWithShape', '1')
    lst = etree.SubElement(grad, qn('a:gsLst'))
    for pos, alfa in ((0, alfa_arriba), (100000, alfa_abajo)):
        gs = etree.SubElement(lst, qn('a:gs'))
        gs.set('pos', str(pos))
        clr = etree.SubElement(gs, qn('a:srgbClr'))
        clr.set('val', _hex(color))
        etree.SubElement(clr, qn('a:alpha')).set('val', str(int(round(alfa * 100000))))
    lin = etree.SubElement(grad, qn('a:lin'))
    lin.set('ang', '5400000')
    lin.set('scaled', '0')
    solido.addprevious(grad)
    sppr.remove(solido)


def _triangulo(shapes, cx, cy, lado, color, arriba=True):
    alto = lado * 0.86
    sh = _forma(shapes, MSO_SHAPE.ISOSCELES_TRIANGLE, cx - lado / 2, cy - alto / 2, lado, alto, color,
                rot=None if arriba else 180)
    return sh


# ----------------------------------------------------------------------------- cálculos

def _ticks(vmax, n=4, entero=False):
    """Marcas limpias del eje (0, 100, 200...) que cubren vmax. Con datos enteros, las marcas también
    son enteras (sin "0.25 personas" que el formato mostraría como 0, 0, 1)."""
    if vmax <= 0:
        return [0, 1]
    crudo = vmax / n
    mag = 10 ** math.floor(math.log10(crudo))
    paso = mag
    for m in (1, 2, 2.5, 5, 10):
        paso = m * mag
        if paso >= crudo:
            break
    if entero:
        paso = max(1, math.ceil(paso))
    tope = math.ceil(vmax / paso - 1e-9) * paso
    return [round(i * paso, 10) for i in range(int(round(tope / paso)) + 1)]


def _suavizar(xs, ys, pasos=10):
    """Curva monótona (Fritsch-Carlson): suave, sin pasarse de los datos ni inventar picos."""
    n = len(xs)
    if n < 3:
        return list(zip(xs, ys))
    dx = [xs[i + 1] - xs[i] for i in range(n - 1)]
    m = [(ys[i + 1] - ys[i]) / dx[i] if dx[i] else 0 for i in range(n - 1)]
    t = [m[0]] + [((m[i - 1] + m[i]) / 2 if m[i - 1] * m[i] > 0 else 0) for i in range(1, n - 1)] + [m[-1]]
    for i in range(n - 1):
        if m[i] == 0:
            t[i] = t[i + 1] = 0
        else:
            a, b = t[i] / m[i], t[i + 1] / m[i]
            s = a * a + b * b
            if s > 9:
                tau = 3 / math.sqrt(s)
                t[i], t[i + 1] = tau * a * m[i], tau * b * m[i]
    pts = []
    for i in range(n - 1):
        h = dx[i]
        for k in range(pasos):
            u = k / pasos
            h00, h10 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u
            h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
            pts.append((xs[i] + u * h, h00 * ys[i] + h10 * h * t[i] + h01 * ys[i + 1] + h11 * h * t[i + 1]))
    pts.append((xs[-1], ys[-1]))
    return pts


def _kde(valores, xs, banda=None):
    n = len(valores)
    if n == 0:
        return [0.0] * len(xs)
    media = sum(valores) / n
    sd = math.sqrt(sum((v - media) ** 2 for v in valores) / max(1, n - 1)) if n > 1 else 0
    orden = sorted(valores)
    iqr = orden[int(0.75 * (n - 1))] - orden[int(0.25 * (n - 1))]
    escala = min(sd, iqr / 1.34) if iqr > 0 else sd
    bw = banda or (0.9 * escala * n ** -0.2 if escala > 0 else ((max(valores) - min(valores)) / 10 or 1.0))
    k = 1 / (n * bw * math.sqrt(2 * math.pi))
    return [k * sum(math.exp(-0.5 * ((x - v) / bw) ** 2) for v in valores) for x in xs]


def _squarify(valores, x, y, w, h):
    """Treemap cuadrado (Bruls et al.): rectángulos lo más cercanos a cuadrados, en el orden recibido."""
    total = float(sum(valores))
    areas = [v / total * w * h for v in valores]
    rects = []

    def peor(fila, lado):
        s = sum(fila)
        return max(max(lado * lado * r / (s * s), (s * s) / (lado * lado * r)) for r in fila)

    def colocar(fila, x, y, w, h):
        s = sum(fila)
        if w >= h:
            ancho = s / h
            yy = y
            for a in fila:
                alto = a / ancho
                rects.append((x, yy, ancho, alto))
                yy += alto
            return x + ancho, y, w - ancho, h
        alto = s / w
        xx = x
        for a in fila:
            ancho = a / alto
            rects.append((xx, y, ancho, alto))
            xx += ancho
        return x, y + alto, w, h - alto

    fila, i = [], 0
    while i < len(areas):
        lado = min(w, h)
        if not fila or peor(fila + [areas[i]], lado) <= peor(fila, lado):
            fila.append(areas[i])
            i += 1
        else:
            x, y, w, h = colocar(fila, x, y, w, h)
            fila = []
    if fila:
        colocar(fila, x, y, w, h)
    return rects


def _persona(shapes, x, y, w, color):
    """Ícono de persona dibujado (cabeza y hombros), de ancho w. Alto = 1.05 w."""
    d = 0.44 * w
    _circulo(shapes, x + w / 2, y + d / 2, d, color)
    alto = 0.52 * w
    _forma(shapes, MSO_SHAPE.ROUND_2_SAME_RECTANGLE, x, y + 1.05 * w - alto, w, alto, color, adj=[0.5, 0.0])


# ----------------------------------------------------------------------------- gráficas

class Graficas:
    """Dibuja las gráficas con la paleta y las fuentes de un cliente.

    fuente: texto de rótulos (Segoe UI por defecto; solo fuentes de Windows y Office).
    fuente_cifras: cifras y valores destacados (la versión semibold de la misma familia).
    """

    def __init__(self, p, fuente='Segoe UI', fuente_cifras='Segoe UI Semibold'):
        self.p = p
        self.f = fuente
        self.fc = fuente_cifras

    # ------------------------------------------------------------ piezas comunes
    def _grupo(self, s, nombre):
        g = s.shapes.add_group_shape()
        try:
            g.name = nombre
        except Exception:
            pass
        return g

    def _texto(self, shapes, x, y, w, h, txt, size=9, color=None, cifra=False, align='l', anchor='m',
               ajustar=False, spc=None, fuente=None):
        tb = shapes.add_textbox(Inches(x), Inches(y), Inches(max(w, 0.05)), Inches(max(h, 0.05)))
        tf = tb.text_frame
        tf.word_wrap = ajustar
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
        for i, linea in enumerate(str(txt).split('\n')):
            par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            par.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
            r = par.add_run()
            r.text = linea
            r.font.name = fuente or (self.fc if cifra else self.f)
            r.font.size = Pt(size)
            r.font.bold = False
            r.font.color.rgb = RGBColor.from_string(_hex(color or self.p['tinta']))
            esp = spc if spc is not None else (-2 * size if size >= 20 else None)   # apple-design §15
            if esp:
                r.font._rPr.set('spc', str(int(round(esp))))
        return tb

    def _ancho(self, txt, size, cifra=False):
        return ancho_texto(str(txt), size, self.fc if cifra else self.f)

    def _recortar(self, txt, ancho, size, cifra=False):
        return recortar(txt, ancho, size, self.fc if cifra else self.f)

    def leyenda(self, shapes, x, y, items, size=8.5, forma='cuadro', hueco=0.22):
        """Leyenda en una fila: muestra de color + nombre. Devuelve el ancho usado."""
        xx = x
        lado = 0.11
        for nombre, color in items:
            if forma == 'linea':
                _rect(shapes, xx, y + 0.085 - 0.012, 0.2, 0.024, color, radio=0.012)
                xx += 0.27
            else:
                _rect(shapes, xx, y + 0.085 - lado / 2, lado, lado, color, radio=0.025)
                xx += lado + 0.07
            w = self._ancho(nombre, size) + 0.02
            self._texto(shapes, xx, y, w + 0.05, 0.17, nombre, size, self.p['tinta2'])
            xx += w + hueco
        return xx - x - hueco

    def _vacio(self, sh, x, y, w, h, txt='Sin datos en el periodo'):
        """Lo que se ve cuando no hay datos: un aviso tranquilo, nunca una gráfica rota."""
        _rect(sh, x, y, w, h, self.p['pista'], radio=0.06, alfa=0.5)
        self._texto(sh, x, y, w, h, txt, 9.5, self.p['tinta3'], align='c')

    def _serie(self, i):
        serie = self.p['serie']
        if i >= len(serie):
            raise ValueError('La paleta tiene %d colores de serie y la gráfica pide %d. Agrupa en "Otros", '
                             'separa en varias gráficas o pasa colores validados en paleta(extra=...).'
                             % (len(serie), i + 1))
        return serie[i]

    # ------------------------------------------------------------ 1. columnas
    def columnas(self, s, x, y, w, h, etiquetas, valores, resaltar=None, series=None, formato=num,
                 valores_visibles='auto', eje=None, grosor_max=0.34, size=9):
        """Columnas verticales. Una serie con un mes o curso resaltado (el resto en gris) o hasta 3 series
        agrupadas con leyenda. resaltar acepta índice (-1 = la última). Base recta, extremo redondeado.
        valores_visibles: 'auto' (todos si son 8 o menos), 'todos', 'resaltada' o 'ninguno'. Si no se ven
        todos los valores, el eje con sus marcas aparece solo (eje=None), para que todo se pueda leer."""
        p = self.p
        g = self._grupo(s, 'Gráfica: columnas')
        sh = g.shapes
        multi = bool(valores) and isinstance(valores[0], (list, tuple))
        datos = [list(v) for v in valores] if multi else [list(valores)]
        n, k = len(etiquetas), len(datos)
        if k > 1 and not series:
            raise ValueError('Con varias series pasa series=[nombres] para la leyenda.')
        todos = valores_visibles == 'todos' or (valores_visibles == 'auto' and n * k <= 8)
        if eje is None:
            eje = not todos
        y0 = y
        if k > 1:
            self.leyenda(sh, x, y, [(series[i], self._serie(i)) for i in range(k)], size=size - 0.5)
            y0 = y + 0.3
        vmax = max([max(d) for d in datos] + [0]) or 1
        izq = 0
        tk = None
        if eje:
            tk = _ticks(vmax, entero=all(float(v).is_integer() for d in datos for v in d))
            vmax = tk[-1]
            izq = max(self._ancho(formato(t), size - 1) for t in tk) + 0.1
        alto_val = 0.24 if valores_visibles != 'ninguno' else 0.06
        base = y + h - 0.3
        techo = y0 + alto_val
        plot_h = base - techo
        px, pw = x + izq, w - izq
        if tk:
            for t in tk[1:]:
                yy = base - t / vmax * plot_h
                _filete(sh, px, yy, px + pw, yy, p['rejilla'])
                self._texto(sh, x, yy - 0.09, izq - 0.08, 0.18, formato(t), size - 1, p['tinta3'], align='r')
        _filete(sh, px, base, px + pw, base, p['rejilla'])
        slot = pw / n
        hueco = 0.02
        ancho_grupo = min(slot * 0.62, grosor_max * k + hueco * (k - 1))
        bw = (ancho_grupo - hueco * (k - 1)) / k
        idx_res = None if resaltar is None else (resaltar % n)
        for i in range(n):
            gx = px + slot * i + (slot - ancho_grupo) / 2
            for j in range(k):
                v = datos[j][i]
                if k > 1:
                    color = self._serie(j)
                else:
                    color = p['primario'] if (idx_res is None or i == idx_res) else p['gris']
                bh = (v / vmax) * plot_h if vmax else 0
                bx = gx + j * (bw + hueco)
                _columna(sh, bx, base, bw, bh, color)
                mostrar = todos or (valores_visibles in ('auto', 'resaltada') and idx_res is not None and i == idx_res)
                if mostrar and valores_visibles != 'ninguno':
                    fuerte = idx_res is not None and i == idx_res
                    self._texto(sh, bx - 0.3, base - bh - 0.22, bw + 0.6, 0.2, formato(v), size,
                                p['tinta'] if (fuerte or idx_res is None) else p['tinta2'], cifra=fuerte or idx_res is None,
                                align='c', anchor='b')
            etq = self._recortar(etiquetas[i], slot - 0.04, size - 0.5)
            fuerte = idx_res is not None and i == idx_res
            self._texto(sh, px + slot * i, base + 0.06, slot, 0.2, etq, size - 0.5,
                        p['tinta'] if fuerte else p['tinta2'], cifra=fuerte, align='c', anchor='t')
        return g

    # ------------------------------------------------------------ 2. barras
    def barras(self, s, x, y, w, h, etiquetas, valores, resaltar=None, formato=num, pista=True,
               etiqueta_arriba=False, ordenar=True, max_filas=10, size=9):
        """Ranking en barras horizontales con pista de fondo (estilo ECharts bar-background).
        El nombre va a la izquierda, recortado con "…" si no cabe; el valor, al final de la pista.
        El nombre arriba de la barra (etiqueta_arriba=True) lo rechazó el usuario en el carrusel (nov/2026)."""
        p = self.p
        g = self._grupo(s, 'Gráfica: barras')
        sh = g.shapes
        filas = list(zip(etiquetas, valores))
        if not filas:
            self._vacio(sh, x, y, w, h)
            return g
        if ordenar:
            filas.sort(key=lambda t: -t[1])
        if len(filas) > max_filas:
            resto = sum(v for _, v in filas[max_filas - 1:])
            filas = filas[:max_filas - 1] + [('Otros (%d)' % (len(filas) - max_filas + 1), resto)]
        n = len(filas)
        vmax = max([v for _, v in filas] + [0]) or 1
        col_val = max(self._ancho(formato(v), size, True) for _, v in filas) + 0.12
        larga = max(self._ancho(e, size) for e, _ in filas)
        etiqueta_arriba = bool(etiqueta_arriba)
        fila_h = h / n
        grosor = min(0.17, fila_h * (0.32 if etiqueta_arriba else 0.5))
        col_etq = 0 if etiqueta_arriba else min(larga + 0.14, w * 0.42)
        tx, tw = x + col_etq, w - col_etq - col_val
        res = None if resaltar is None else resaltar % n
        for i, (e, v) in enumerate(filas):
            fy = y + fila_h * i
            if etiqueta_arriba:
                by = fy + fila_h - grosor - fila_h * 0.16
                self._texto(sh, x, by - 0.215, w - col_val, 0.19, self._recortar(e, w - col_val, size),
                            size, p['tinta'], anchor='b')
            else:
                by = fy + (fila_h - grosor) / 2
                self._texto(sh, x, by - 0.05, col_etq - 0.14, grosor + 0.1, self._recortar(e, col_etq - 0.14, size),
                            size, p['tinta'], align='r')
            if pista:
                _barra(sh, tx, by, tw, grosor, p['pista'])
            color = p['primario'] if (res is None or i == res) else p['gris']
            _barra(sh, tx, by, tw * v / vmax, grosor, color)
            self._texto(sh, tx + tw + 0.1, by - 0.06, col_val - 0.1, grosor + 0.12, formato(v), size,
                        p['tinta'], cifra=True, align='l')
        return g

    # ------------------------------------------------------------ 3. piruletas
    def piruletas(self, s, x, y, w, h, etiquetas, valores, resaltar=None, formato=num, ordenar=True, size=9):
        """Ranking con tallo fino y punto (lollipop): más aire que las barras cuando son muchas filas."""
        p = self.p
        g = self._grupo(s, 'Gráfica: piruletas')
        sh = g.shapes
        filas = sorted(zip(etiquetas, valores), key=lambda t: -t[1]) if ordenar else list(zip(etiquetas, valores))
        if not filas:
            self._vacio(sh, x, y, w, h)
            return g
        n = len(filas)
        vmax = max([v for _, v in filas] + [0]) or 1
        col_etq = min(max(self._ancho(e, size) for e, _ in filas) + 0.16, w * 0.4)
        col_val = max(self._ancho(formato(v), size, True) for _, v in filas) + 0.16
        tx, tw = x + col_etq, w - col_etq - col_val
        fila_h = h / n
        res = None if resaltar is None else resaltar % n
        d = min(0.13, fila_h * 0.55)
        for i, (e, v) in enumerate(filas):
            cy = y + fila_h * (i + 0.5)
            self._texto(sh, x, cy - 0.1, col_etq - 0.16, 0.2, self._recortar(e, col_etq - 0.16, size), size,
                        p['tinta'], align='r')
            color = p['primario'] if (res is None or i == res) else p['gris']
            fin = tx + tw * v / vmax
            _filete(sh, tx, cy, fin, cy, color, grosor=1.75)
            _circulo(sh, fin, cy, d, color, anillo=p['fondo'])
            self._texto(sh, fin + d / 2 + 0.07, cy - 0.1, col_val, 0.2, formato(v), size, p['tinta'], cifra=True)
        _filete(sh, tx, y, tx, y + h, p['rejilla'])
        return g

    # ------------------------------------------------------------ 4. pesas
    def pesas(self, s, x, y, w, h, etiquetas, antes, despues, nombres=('Mes anterior', 'Mes actual'),
              formato=num, minimo=None, maximo=None, size=9):
        """Antes y después por fila (dumbbell): dos tonos del mismo color unidos por una línea fina."""
        p = self.p
        g = self._grupo(s, 'Gráfica: pesas')
        sh = g.shapes
        c_antes, c_despues = p['medio'], p['primario']
        self.leyenda(sh, x, y, [(nombres[0], c_antes), (nombres[1], c_despues)], size=size - 0.5)
        y0 = y + 0.34
        n = len(etiquetas)
        lo = minimo if minimo is not None else min(min(antes), min(despues))
        hi = maximo if maximo is not None else max(max(antes), max(despues))
        if hi == lo:
            hi = lo + 1
        rango = hi - lo
        lo, hi = lo - rango * 0.04, hi + rango * 0.04
        col_etq = min(max(self._ancho(e, size) for e in etiquetas) + 0.18, w * 0.36)
        mx = max(self._ancho(formato(v), size, True) for v in list(antes) + list(despues)) + 0.1
        tx, tw = x + col_etq + mx, w - col_etq - 2 * mx
        fila_h = (y + h - y0) / n
        d = min(0.14, fila_h * 0.5)
        for i, e in enumerate(etiquetas):
            cy = y0 + fila_h * (i + 0.5)
            self._texto(sh, x, cy - 0.1, col_etq - 0.18, 0.2, self._recortar(e, col_etq - 0.18, size), size,
                        p['tinta'], align='r')
            _filete(sh, tx, cy, tx + tw, cy, p['rejilla'])
            xa = tx + tw * (antes[i] - lo) / (hi - lo)
            xd = tx + tw * (despues[i] - lo) / (hi - lo)
            _filete(sh, min(xa, xd), cy, max(xa, xd), cy, p['medio'], grosor=2.25)
            _circulo(sh, xa, cy, d, c_antes, anillo=p['fondo'])
            _circulo(sh, xd, cy, d, c_despues, anillo=p['fondo'])
            izq, der = (xa, xd) if xa <= xd else (xd, xa)
            v_izq, v_der = (antes[i], despues[i]) if xa <= xd else (despues[i], antes[i])
            self._texto(sh, izq - d / 2 - 0.06 - mx, cy - 0.1, mx, 0.2, formato(v_izq), size - 0.5,
                        p['tinta2'] if v_izq == antes[i] and xa <= xd else p['tinta'], cifra=True, align='r')
            self._texto(sh, der + d / 2 + 0.06, cy - 0.1, mx, 0.2, formato(v_der), size - 0.5,
                        p['tinta'] if (v_der == despues[i] and xd >= xa) else p['tinta2'], cifra=True)
        return g

    # ------------------------------------------------------------ 5. línea
    def linea(self, s, x, y, w, h, etiquetas, series, suave=True, area=None, formato=num, eje=True,
              marcar_ultimo=True, size=9, minimo_cero=True):
        """Línea en el tiempo. series = [(nombre, valores), ...] (hasta 4, con leyenda si son 2 o más).
        Una sola serie lleva lavado de área en degradado. Etiqueta al final de cada línea."""
        p = self.p
        g = self._grupo(s, 'Gráfica: línea')
        sh = g.shapes
        k = len(series)
        area = (k == 1) if area is None else area
        y0 = y
        if k > 1:
            self.leyenda(sh, x, y, [(series[i][0], self._serie(i)) for i in range(k)], size=size - 0.5, forma='linea')
            y0 = y + 0.32
        todos = [v for _, vals in series for v in vals]
        vmax = max(todos + [0]) or 1
        vmin = 0 if minimo_cero else min(todos)
        tk = _ticks(vmax - vmin, entero=all(float(v).is_integer() for v in todos)) if eje else None
        if tk:
            tk = [vmin + t for t in tk]
            vmax = tk[-1]
        izq = (max(self._ancho(formato(t), size - 1) for t in tk) + 0.12) if tk else 0
        der = max(self._ancho(formato(vals[-1]), size, True) for _, vals in series) + 0.16
        base = y + h - 0.3
        techo = y0 + 0.08
        px, pw = x + izq, w - izq - der
        plot_h = base - techo
        n = len(etiquetas)

        def cx(i):
            return px + (pw * i / (n - 1) if n > 1 else pw / 2)

        def cy(v):
            return base - (v - vmin) / ((vmax - vmin) or 1) * plot_h

        if tk:
            for t in tk:
                yy = cy(t)
                _filete(sh, px, yy, px + pw, yy, p['rejilla'])
                self._texto(sh, x, yy - 0.09, izq - 0.1, 0.18, formato(t), size - 1, p['tinta3'], align='r')
        else:
            _filete(sh, px, base, px + pw, base, p['rejilla'])
        paso = max(1, math.ceil(n / max(1, int(pw / 0.55))))
        visibles = list(range(0, n, paso))
        if visibles[-1] != n - 1:            # la última siempre se ve, sin quedar pegada a la anterior
            if (n - 1) - visibles[-1] < paso * 0.75:
                visibles[-1] = n - 1
            else:
                visibles.append(n - 1)
        for i in visibles:
            e = etiquetas[i]
            self._texto(sh, cx(i) - 0.4, base + 0.07, 0.8, 0.2, self._recortar(e, 0.8, size - 0.5), size - 0.5,
                        p['tinta2'], align='c', anchor='t')
        for j, (nombre, vals) in enumerate(series):
            color = self._serie(j) if k > 1 else p['primario']
            xs = [cx(i) for i in range(len(vals))]
            ys = [cy(v) for v in vals]
            if len(vals) < 2:                     # un solo punto: sin línea, solo el punto y su valor
                if vals:
                    _circulo(sh, xs[0], ys[0], 0.12, color, anillo=p['fondo'])
                    self._texto(sh, xs[0] + 0.1, ys[0] - 0.11, der, 0.22, formato(vals[0]), size, p['tinta'], cifra=True)
                continue
            pts = _suavizar(xs, ys) if (suave and len(vals) > 2) else list(zip(xs, ys))
            if area:
                poly = [(pts[0][0], base)] + pts + [(pts[-1][0], base)]
                a = _poligono(sh, poly, color, alfa=0.2)
                _degradado_vertical(a, color, 0.22, 0.02)
            _poligono(sh, pts, None, linea=color, grosor=2.0, cerrar=False, cap='rnd', redondo=True)
            if marcar_ultimo:
                _circulo(sh, xs[-1], ys[-1], 0.12, color, anillo=p['fondo'])
                etq = formato(vals[-1])
                self._texto(sh, xs[-1] + 0.1, ys[-1] - 0.11, der, 0.22, etq, size, p['tinta'], cifra=True)
        return g

    # ------------------------------------------------------------ 6. minilínea
    def minilinea(self, s, x, y, w, h, valores, area=True):
        """Tendencia mínima para una tarjeta: línea en gris de de-énfasis y el último punto en el color."""
        p = self.p
        g = self._grupo(s, 'Gráfica: minilínea')
        sh = g.shapes
        n = len(valores)
        if n < 2:
            return g
        vmax, vmin = max(valores), min(valores)
        rango = (vmax - vmin) or 1
        xs = [x + (w * i / (n - 1) if n > 1 else w / 2) for i in range(n)]
        ys = [y + h - 0.04 - (v - vmin) / rango * (h - 0.1) for v in valores]
        pts = _suavizar(xs, ys) if n > 2 else list(zip(xs, ys))
        if area:
            a = _poligono(sh, [(pts[0][0], y + h)] + pts + [(pts[-1][0], y + h)], p['primario'], alfa=0.15)
            _degradado_vertical(a, p['primario'], 0.16, 0.0)
        _poligono(sh, pts, None, linea=p['gris'] if not area else p['medio'], grosor=1.5, cerrar=False, cap='rnd', redondo=True)
        _circulo(sh, xs[-1], ys[-1], 0.09, p['primario'], anillo=p['fondo'], grosor_anillo=1.25)
        return g

    # ------------------------------------------------------------ 7. anillo
    def anillo(self, s, x, y, d, valor, etiqueta=None, texto=None, grosor=None, color=None):
        """Medidor circular: un solo porcentaje contra su total (adopción, finalización).
        Pista en un paso claro del mismo tono; el arco empieza a las 12 y avanza en sentido horario."""
        p = self.p
        g = self._grupo(s, 'Gráfica: anillo')
        sh = g.shapes
        grosor = grosor or d * 0.085
        r = d / 2 - grosor / 2
        cx, cy = x + d / 2, y + d / 2
        color = color or p['primario']
        v = max(0.0, min(1.0, valor))
        _aro(sh, cx, cy, r, grosor, p['pista'])
        if v >= 0.9995:
            _aro(sh, cx, cy, r, grosor, color)
        elif v > 0:
            _arco(sh, cx, cy, r, 270, 270 + 360 * v, grosor, color)
        txt = texto if texto is not None else pct(valor)
        size_cifra = max(14, min(44, d * 72 * 0.27))
        hay_etq = bool(etiqueta)
        alto_c = size_cifra / 72 * 1.25
        bloque = alto_c + (0.2 if hay_etq else 0)
        top = cy - bloque / 2
        self._texto(sh, x, top, d, alto_c, txt, size_cifra, p['tinta'], cifra=True, align='c')
        if hay_etq:
            ancho = (r - grosor / 2) * 2 * 0.86
            self._texto(sh, cx - ancho / 2, top + alto_c - 0.02, ancho, 0.22,
                        self._recortar(etiqueta, ancho, 9), 9, p['tinta2'], align='c', anchor='t')
        return g

    # ------------------------------------------------------------ 8. medidor
    def medidor(self, s, x, y, w, valor, etiqueta=None, texto=None, barrido=240, extremos=('0%', '100%')):
        """Medidor de arco abierto (estilo ECharts gauge / ApexCharts semicírculo), con extremos redondeados."""
        p = self.p
        g = self._grupo(s, 'Gráfica: medidor')
        sh = g.shapes
        grosor = w * 0.075
        r = w / 2 - grosor / 2
        cx, cy = x + w / 2, y + w / 2
        ini = 90 + (360 - barrido) / 2
        fin = ini + barrido
        v = max(0.0, min(1.0, valor))
        _arco(sh, cx, cy, r, ini, fin, grosor, p['pista'])
        if v > 0:
            _arco(sh, cx, cy, r, ini, ini + barrido * v, grosor, p['primario'])
        size_cifra = max(16, min(44, w * 72 * 0.25))
        txt = texto if texto is not None else pct(valor)
        alto_c = size_cifra / 72 * 1.25
        self._texto(sh, x, cy - alto_c * 0.62, w, alto_c, txt, size_cifra, p['tinta'], cifra=True, align='c')
        if etiqueta:
            self._texto(sh, x + w * 0.15, cy + alto_c * 0.38, w * 0.7, 0.22, self._recortar(etiqueta, w * 0.7, 9),
                        9, p['tinta2'], align='c', anchor='t')
        if extremos and barrido < 300:
            for ang, txt_e in ((ini, extremos[0]), (fin, extremos[1])):
                ex = cx + r * math.cos(math.radians(ang))
                ey = cy + r * math.sin(math.radians(ang)) + grosor / 2 + 0.05
                self._texto(sh, ex - 0.35, ey, 0.7, 0.18, txt_e, 8, p['tinta3'], align='c', anchor='t')
        return g

    # ------------------------------------------------------------ 9. barra segmentada
    def segmentada(self, s, x, y, w, partes, alto=0.3, colores=None, formato=num, size=9, leyenda=True):
        """Un total partido en partes (máx. 6): bloques con 4 px de radio y 2 px de separación.
        La parte lleva su porcentaje adentro si cabe; si no, el valor pasa a la leyenda."""
        p = self.p
        g = self._grupo(s, 'Gráfica: barra segmentada')
        sh = g.shapes
        partes = [(n, v) for n, v in partes]
        total = sum(v for _, v in partes) or 1
        colores = colores or ordinal(p, len(partes))
        hueco = 0.025
        positivas = sum(1 for _, v in partes if v > 0)
        if positivas == 0:                          # sin datos: la pista vacía, no un hueco en blanco
            _rect(sh, x, y, w, alto, p['pista'], radio=0.04)
        ancho_util = w - hueco * max(0, positivas - 1)
        xx = x
        sin_rotulo = set()
        for i, (nombre, v) in enumerate(partes):
            if v <= 0:
                continue
            bw = ancho_util * v / total
            _rect(sh, xx, y, bw, alto, colores[i], radio=0.04)
            rot = pct(v / total)
            if self._ancho(rot, size, True) + 0.16 <= bw:
                self._texto(sh, xx + 0.08, y, bw - 0.1, alto, rot, size, sobre(colores[i], p), cifra=True)
            else:
                sin_rotulo.add(i)
            xx += bw + hueco
        if leyenda:
            items = []
            for i, (nombre, v) in enumerate(partes):
                extra = (' · ' + pct(v / total)) if i in sin_rotulo else ''
                items.append((nombre + ' ' + formato(v) + extra, colores[i]))
            self.leyenda(sh, x, y + alto + 0.12, items, size=size - 0.5)
        return g

    # ------------------------------------------------------------ 10. dona
    def dona(self, s, x, y, d, partes, centro=None, rotulo_centro=None, colores=None, formato=num,
             leyenda=True, ancho_leyenda=2.2, redondeada=True, size=9):
        """Dona con separación entre partes y extremos redondeados (estilo ECharts pie-borderRadius).
        Úsala solo para ver de un vistazo cómo se reparte un total en 2 a 5 partes que no estén parejas;
        para comparar partes, mejor barras o la barra segmentada (catalogo.md)."""
        p = self.p
        g = self._grupo(s, 'Gráfica: dona')
        sh = g.shapes
        partes = [(n, v) for n, v in partes]
        suma = sum(v for _, v in partes)
        total = suma or 1
        colores = colores or ordinal(p, len(partes))
        grosor = d * 0.12
        r = d / 2 - grosor / 2
        cx, cy = x + d / 2, y + d / 2
        if suma <= 0:
            _aro(sh, cx, cy, r, grosor, p['pista'])
        hueco_grados = 3.0 if len([v for _, v in partes if v > 0]) > 1 else 0
        cap_grados = math.degrees((grosor / 2) / r) if redondeada else 0
        ang = 270.0
        for i, (nombre, v) in enumerate(partes):
            if v <= 0:
                continue
            barrido = 360.0 * v / total
            if barrido >= 359.9:
                _aro(sh, cx, cy, r, grosor, colores[i])
                break
            ini, fin = ang + hueco_grados / 2, ang + barrido - hueco_grados / 2
            if redondeada and (fin - ini) > 2 * cap_grados + 0.5:
                _arco(sh, cx, cy, r, ini + cap_grados, fin - cap_grados, grosor, colores[i], cap='rnd')
            elif fin > ini:
                _arco(sh, cx, cy, r, ini, fin, grosor, colores[i], cap='flat')
            ang += barrido
        centro = centro if centro is not None else formato(suma)
        size_c = max(14, min(36, d * 72 * 0.2))
        alto_c = size_c / 72 * 1.25
        bloque = alto_c + (0.2 if rotulo_centro else 0)
        top = cy - bloque / 2
        self._texto(sh, x, top, d, alto_c, centro, size_c, p['tinta'], cifra=True, align='c')
        if rotulo_centro:
            ancho = (r - grosor / 2) * 2 * 0.8
            self._texto(sh, cx - ancho / 2, top + alto_c - 0.02, ancho, 0.2, self._recortar(rotulo_centro, ancho, 8.5),
                        8.5, p['tinta2'], align='c', anchor='t')
        if leyenda:
            lx = x + d + 0.3
            fila = 0.34
            ly = cy - fila * len(partes) / 2
            col_v = max(self._ancho(formato(v), size, True) for _, v in partes) + 0.08
            col_p = self._ancho('100%', size - 0.5) + 0.06
            for i, (nombre, v) in enumerate(partes):
                yy = ly + fila * i
                _rect(sh, lx, yy + fila / 2 - 0.055, 0.11, 0.11, colores[i], radio=0.025)
                nw = ancho_leyenda - 0.2 - col_v - col_p
                self._texto(sh, lx + 0.18, yy, nw, fila, self._recortar(nombre, nw, size), size, p['tinta'])
                self._texto(sh, lx + 0.18 + nw, yy, col_v, fila, formato(v), size, p['tinta'], cifra=True, align='r')
                self._texto(sh, lx + 0.18 + nw + col_v, yy, col_p, fila, pct(v / total), size - 0.5,
                            p['tinta2'], align='r')
        return g

    # ------------------------------------------------------------ 11. waffle
    def waffle(self, s, x, y, lado, valor, filas=10, columnas=10, color=None):
        """Cuadrícula de 100 cuadros: "63 de cada 100". Se llena por filas, de arriba a la izquierda."""
        p = self.p
        g = self._grupo(s, 'Gráfica: waffle')
        sh = g.shapes
        total = filas * columnas
        llenos = int(round(max(0.0, min(1.0, valor)) * total))
        paso = lado / columnas
        celda = paso * 0.82
        color = color or p['primario']
        for i in range(total):
            fx, fy = i % columnas, i // columnas
            _rect(sh, x + fx * paso, y + fy * paso, celda, celda, color if i < llenos else p['pista'], radio=celda * 0.18)
        return g

    # ------------------------------------------------------------ 12. pictograma
    def pictograma(self, s, x, y, w, valor, total=10, por_fila=None, color=None, alto_max=0.62):
        """Personas: "7 de cada 10". Las llenas en el color; el resto en la pista del mismo tono.
        por_fila parte el total en varias filas (10 en 2 filas de 5)."""
        p = self.p
        g = self._grupo(s, 'Gráfica: pictograma')
        sh = g.shapes
        llenos = int(math.floor(max(0.0, min(1.0, valor)) * total + 0.5))
        por_fila = por_fila or total
        paso = w / por_fila
        ancho = min(paso * 0.72, alto_max / 1.05)
        color = color or p['primario']
        for i in range(total):
            fx, fy = i % por_fila, i // por_fila
            _persona(sh, x + paso * fx + (paso - ancho) / 2, y + fy * ancho * 1.32, ancho,
                     color if i < llenos else p['pista'])
        return g

    # ------------------------------------------------------------ 13. barras radiales
    def barras_radiales(self, s, x, y, d, partes, formato=pct, barrido=270, size=9):
        """Arcos concéntricos con extremo redondeado (estilo ECharts polar roundCap): hasta 5 porcentajes,
        cada uno contra su propio total. Rótulo y valor a la izquierda del inicio de cada arco."""
        p = self.p
        g = self._grupo(s, 'Gráfica: barras radiales')
        sh = g.shapes
        n = len(partes)
        cx, cy = x + d / 2, y + d / 2
        r_ext = d / 2
        r_int = d * 0.16
        paso = (r_ext - r_int) / n
        grosor = paso * 0.62
        for i, (nombre, v) in enumerate(partes):
            r = r_ext - paso * i - grosor / 2
            _arco(sh, cx, cy, r, 270, 270 + barrido, grosor, p['pista'])
            v = max(0.0, min(1.0, v))
            if v > 0:
                _arco(sh, cx, cy, r, 270, 270 + barrido * v, grosor, p['primario'] if i == 0 else mezclar(p['primario'], p['fondo'], 0.18 * i))
            etq = formato(v)
            wv = self._ancho(etq, size, True)
            borde = cx - grosor / 2 - 0.07          # deja libre el extremo redondeado del arco
            self._texto(sh, borde - wv, cy - r - 0.1, wv, 0.2, etq, size, p['tinta'], cifra=True, align='r')
            nom = self._recortar(nombre, 2.1, size)
            wn = self._ancho(nom, size)
            self._texto(sh, borde - wv - 0.08 - wn, cy - r - 0.1, wn + 0.02, 0.2, nom, size, p['tinta2'], align='r')
        return g

    # ------------------------------------------------------------ 14. embudo
    def embudo(self, s, x, y, w, h, etapas, formato=num, conversion=True, size=9):
        """Etapas que se van quedando (inscritos → iniciaron → completaron): barras centradas en tonos
        ordenados del mismo color, con el porcentaje que pasa de una etapa a la siguiente."""
        p = self.p
        g = self._grupo(s, 'Gráfica: embudo')
        sh = g.shapes
        n = len(etapas)
        colores = ordinal(p, n)
        col_etq = min(max(self._ancho(e, size) for e, _ in etapas) + 0.2, w * 0.3)
        col_val = max(self._ancho(formato(v), size + 1, True) for _, v in etapas) + 0.2
        bx, bw = x + col_etq, w - col_etq - col_val
        vmax = max(v for _, v in etapas) or 1
        fila_h = h / n
        alto = fila_h * 0.56
        for i, (e, v) in enumerate(etapas):
            fy = y + fila_h * i + (fila_h - alto) / 2
            if v > 0:                               # una etapa en cero no dibuja barra (no inventa ancho)
                ancho = max(0.06, bw * v / vmax)
                _rect(sh, bx + (bw - ancho) / 2, fy, ancho, alto, colores[i], radio=0.045)
            self._texto(sh, x, fy, col_etq - 0.2, alto, self._recortar(e, col_etq - 0.2, size), size, p['tinta'], align='r')
            self._texto(sh, bx + bw + 0.16, fy, col_val, alto, formato(v), size + 1, p['tinta'], cifra=True)
            if conversion and i > 0 and etapas[i - 1][1]:
                tasa = pct(v / etapas[i - 1][1])
                ty = y + fila_h * i - 0.09
                tw_ = self._ancho(tasa + ' pasa', size - 1) + 0.04
                self._texto(sh, bx + bw / 2 - tw_ / 2 + 0.07, ty, tw_, 0.18, tasa + ' pasa', size - 1, p['tinta2'], align='l')
                _triangulo(sh, bx + bw / 2 - tw_ / 2 - 0.04, ty + 0.09, 0.07, p['tinta3'], arriba=False)
        return g

    # ------------------------------------------------------------ 15. mapa de calor
    def mapa_calor(self, s, x, y, w, h, filas, columnas, matriz, formato=num, valores_visibles=True,
                   clases=6, escala=True, size=8.5):
        """Cuadrícula de un solo tono, de claro a oscuro (hora × día, curso × mes). Hasta 7 clases."""
        p = self.p
        g = self._grupo(s, 'Gráfica: mapa de calor')
        sh = g.shapes
        tonos = secuencial(p, clases)
        vmax = max(max(f) for f in matriz) or 1
        col_etq = max(self._ancho(f, size) for f in filas) + 0.14
        alto_col = 0.24
        alto_esc = 0.32 if escala else 0
        gx, gy = x + col_etq, y + alto_col
        gw, gh = w - col_etq, h - alto_col - alto_esc
        cw, ch = gw / len(columnas), gh / len(filas)
        paso_c = max(1, math.ceil(max(self._ancho(c, size - 0.5) for c in columnas) / (cw * 0.95)))
        for j, c in enumerate(columnas):
            if j % paso_c == 0:
                self._texto(sh, gx + cw * j - 0.2, y, cw + 0.4, alto_col - 0.04, c, size - 0.5, p['tinta2'], align='c', anchor='b')
        for i, fila in enumerate(filas):
            self._texto(sh, x, gy + ch * i, col_etq - 0.12, ch, self._recortar(fila, col_etq - 0.12, size), size,
                        p['tinta2'], align='r')
            for j, v in enumerate(matriz[i]):
                k = 0 if v <= 0 else min(clases - 1, 1 + int((v / vmax) * (clases - 1) - 1e-9))
                cx_, cy_ = gx + cw * j + 0.015, gy + ch * i + 0.015
                _rect(sh, cx_, cy_, cw - 0.03, ch - 0.03, tonos[k], radio=min(0.04, (cw - 0.03) / 3))
                etq = formato(v)
                if valores_visibles and v > 0 and self._ancho(etq, size - 1) + 0.04 <= cw - 0.03 and ch >= 0.18:
                    self._texto(sh, cx_, cy_, cw - 0.03, ch - 0.03, etq, size - 1, sobre(tonos[k], p), align='c')
        if escala:
            ey = y + h - 0.16
            self._texto(sh, gx, ey - 0.02, 0.5, 0.18, 'Menos', 8, p['tinta3'])
            ex = gx + self._ancho('Menos', 8) + 0.08
            for k, t in enumerate(tonos):
                _rect(sh, ex + k * 0.2, ey + 0.015, 0.16, 0.14, t, radio=0.03)
            self._texto(sh, ex + clases * 0.2 + 0.04, ey - 0.02, 0.5, 0.18, 'Más', 8, p['tinta3'])
        return g

    def calendario(self, s, x, y, w, h, anio, mes, por_dia, formato=num, clases=5, size=8.5):
        """Calendario del mes (L a D) con cada día coloreado por su actividad: por_dia = {día: valor}."""
        p = self.p
        g = self._grupo(s, 'Gráfica: calendario')
        sh = g.shapes
        tonos = secuencial(p, clases)
        primero, dias = calendar.monthrange(anio, mes)      # 0 = lunes
        semanas = math.ceil((primero + dias) / 7)
        nombres = ['L', 'M', 'M', 'J', 'V', 'S', 'D']
        alto_cab = 0.24
        alto_esc = 0.3
        cw = w / 7
        ch = (h - alto_cab - alto_esc) / semanas
        vmax = max(list(por_dia.values()) + [0]) or 1
        for j, nm in enumerate(nombres):
            self._texto(sh, x + cw * j, y, cw, alto_cab - 0.04, nm, size, p['tinta2'], align='c', anchor='b')
        for dia in range(1, dias + 1):
            pos = primero + dia - 1
            fx, fy = pos % 7, pos // 7
            v = por_dia.get(dia, 0)
            k = 0 if v <= 0 else min(clases - 1, 1 + int((v / vmax) * (clases - 1) - 1e-9))
            cx_, cy_ = x + cw * fx + 0.02, y + alto_cab + ch * fy + 0.02
            _rect(sh, cx_, cy_, cw - 0.04, ch - 0.04, tonos[k], radio=0.05)
            self._texto(sh, cx_ + 0.05, cy_ + 0.03, cw - 0.1, 0.16, str(dia), size - 1.5, sobre(tonos[k], p), anchor='t')
        ey = y + h - 0.16
        self._texto(sh, x, ey - 0.02, 0.5, 0.18, 'Menos', 8, p['tinta3'])
        ex = x + self._ancho('Menos', 8) + 0.08
        for k, t in enumerate(tonos):
            _rect(sh, ex + k * 0.2, ey + 0.015, 0.16, 0.14, t, radio=0.03)
        self._texto(sh, ex + clases * 0.2 + 0.04, ey - 0.02, 0.5, 0.18, 'Más', 8, p['tinta3'])
        return g

    # ------------------------------------------------------------ 16. treemap
    def treemap(self, s, x, y, w, h, partes, resaltar=0, max_partes=8, formato=num, size=9):
        """Cuánto pesa cada parte del total (concentración en un curso). El área es el valor; el color
        resalta una parte y el resto va en un tono suave. La cola pasa a "Otros"."""
        p = self.p
        g = self._grupo(s, 'Gráfica: treemap')
        sh = g.shapes
        partes = sorted([(n, v) for n, v in partes if v > 0], key=lambda t: -t[1])
        if not partes:
            self._vacio(sh, x, y, w, h)
            return g
        if len(partes) > max_partes:
            resto = partes[max_partes - 1:]
            partes = partes[:max_partes - 1] + [('Otros (%d)' % len(resto), sum(v for _, v in resto))]
        total = sum(v for _, v in partes) or 1
        rects = _squarify([v for _, v in partes], x, y, w, h)
        hueco = 0.025
        for i, ((nombre, v), (rx, ry, rw, rh)) in enumerate(zip(partes, rects)):
            color = p['primario'] if i == resaltar else (p['suave'] if i % 2 else p['pista'])
            _rect(sh, rx + hueco / 2, ry + hueco / 2, rw - hueco, rh - hueco, color, radio=0.04)
            tinta = sobre(color, p) if i == resaltar else p['tinta']
            tinta2 = tinta if i == resaltar else p['tinta2']
            if rw > 0.55 and rh > 0.42:
                nom = self._recortar(nombre, rw - 0.2, size)
                self._texto(sh, rx + 0.1, ry + 0.08, rw - 0.2, 0.2, nom, size, tinta, anchor='t')
                self._texto(sh, rx + 0.1, ry + 0.27, rw - 0.2, 0.22, formato(v) + '  ·  ' + pct(v / total),
                            size, tinta2, cifra=True, anchor='t')
        return g

    # ------------------------------------------------------------ 17. crestas (ridgeline)
    def crestas(self, s, x, y, w, h, grupos, minimo=None, maximo=None, formato=num, solape=0.6,
                marcar_mediana=True, size=9, unidad=''):
        """Distribuciones apiladas (ridgeline / joyplot): una cresta por grupo, coloreada de claro a oscuro
        según su mediana. Sirve para comparar formas (horas por curso, notas por área)."""
        p = self.p
        g = self._grupo(s, 'Gráfica: crestas')
        sh = g.shapes
        todos = [v for _, vals in grupos for v in vals]
        if not todos:
            self._vacio(sh, x, y, w, h)
            return g
        lo = minimo if minimo is not None else min(todos)
        hi = maximo if maximo is not None else max(todos)
        if hi == lo:
            hi = lo + 1
        col_etq = max(self._ancho(n, size) for n, _ in grupos) + 0.18
        alto_eje = 0.28
        px, pw = x + col_etq, w - col_etq
        n = len(grupos)
        fila_h = (h - alto_eje) / (n + solape)
        xs = [lo + (hi - lo) * i / 79 for i in range(80)]
        dens = [_kde(vals, xs) for _, vals in grupos]
        dmax = max(max(d) for d in dens) or 1
        medianas = [sorted(v)[len(v) // 2] if v else lo for _, v in grupos]
        m_lo, m_hi = min(medianas), max(medianas)
        for i, ((nombre, vals), d) in enumerate(zip(grupos, dens)):
            base = y + fila_h * (i + 1 + solape)
            t = 0.5 if m_hi == m_lo else (medianas[i] - m_lo) / (m_hi - m_lo)
            color = mezclar(p['primario'], p['fondo'], 0.62 - 0.62 * t)
            pts = [(px + pw * (xv - lo) / (hi - lo), base - (dv / dmax) * fila_h * (1 + solape)) for xv, dv in zip(xs, d)]
            _poligono(sh, [(px, base)] + pts + [(px + pw, base)], color, linea=p['fondo'], grosor=1.5)
            _filete(sh, px, base, px + pw, base, p['rejilla'])
            if marcar_mediana and vals:
                mx_ = px + pw * (medianas[i] - lo) / (hi - lo)
                _filete(sh, mx_, base - fila_h * 0.55, mx_, base, p['tinta'], grosor=1.0)
            self._texto(sh, x, base - 0.2, col_etq - 0.16, 0.2, self._recortar(nombre, col_etq - 0.16, size), size,
                        p['tinta'], align='r', anchor='b')
        for t in _ticks(hi - lo, 4):
            v = lo + t
            if v > hi + 1e-9:
                continue
            tx = px + pw * (v - lo) / (hi - lo)
            self._texto(sh, tx - 0.4, y + h - alto_eje + 0.06, 0.8, 0.18, formato(v) + unidad, size - 1, p['tinta3'], align='c', anchor='t')
        return g

    # ------------------------------------------------------------ 18. rango
    def rango(self, s, x, y, w, h, etiquetas, estadisticos, minimo=0, maximo=100, formato=num, size=9):
        """Dispersión por fila (inspirado en boxplot y velas de ECharts): línea fina de mínimo a máximo,
        banda del 50% central y punto en la mediana. estadisticos = [dict(min, p25, mediana, p75, max)]."""
        p = self.p
        g = self._grupo(s, 'Gráfica: rango')
        sh = g.shapes
        n = len(etiquetas)
        col_etq = min(max(self._ancho(e, size) for e in etiquetas) + 0.18, w * 0.36)
        col_val = self._ancho(formato(maximo), size, True) + 0.18
        alto_eje = 0.26
        tx, tw = x + col_etq, w - col_etq - col_val
        fila_h = (h - alto_eje) / n
        banda = min(0.16, fila_h * 0.45)

        def px(v):
            return tx + tw * (v - minimo) / ((maximo - minimo) or 1)

        for t in _ticks(maximo - minimo, 4):
            v = minimo + t
            if v > maximo + 1e-9:
                continue
            _filete(sh, px(v), y, px(v), y + h - alto_eje, p['rejilla'])
            self._texto(sh, px(v) - 0.3, y + h - alto_eje + 0.05, 0.6, 0.18, formato(v), size - 1, p['tinta3'], align='c', anchor='t')
        for i, (e, st) in enumerate(zip(etiquetas, estadisticos)):
            cy = y + fila_h * (i + 0.5)
            self._texto(sh, x, cy - 0.1, col_etq - 0.18, 0.2, self._recortar(e, col_etq - 0.18, size), size, p['tinta'], align='r')
            _filete(sh, px(st['min']), cy, px(st['max']), cy, p['medio'], grosor=1.25)
            ancho = max(0.02, px(st['p75']) - px(st['p25']))
            _rect(sh, px(st['p25']), cy - banda / 2, ancho, banda, p['suave'], radio=banda / 2)
            _circulo(sh, px(st['mediana']), cy, banda * 0.95, p['primario'], anillo=p['fondo'])
            self._texto(sh, tx + tw + 0.12, cy - 0.1, col_val, 0.2, formato(st['mediana']), size, p['tinta'], cifra=True)
        return g

    # ------------------------------------------------------------ 19. cifra
    def cifra(self, s, x, y, w, h, valor, etiqueta, delta=None, periodo=None, subir_es_bueno=True,
              tendencia=None, formato_delta=None, fondo=None, size_max=40):
        """Tarjeta de una cifra (dataviz: stat tile): rótulo, valor, variación contra un periodo con nombre
        y, si se da, la tendencia. La variación lleva flecha dibujada y texto: nunca solo color."""
        p = self.p
        g = self._grupo(s, 'Gráfica: cifra')
        sh = g.shapes
        pad = 0.18 if fondo else 0.0
        if fondo:
            _rect(sh, x, y, w, h, fondo, radio=0.08)
        ix, iw = x + pad, w - 2 * pad
        iy = y + pad
        self._texto(sh, ix, iy, iw, 0.22, self._recortar(etiqueta, iw, 10), 10, p['tinta2'], anchor='t')
        hay_tend = bool(tendencia) and len(tendencia) > 1
        ancho_v = iw * (0.56 if hay_tend else 1.0)
        size_v = size_max
        while size_v > 18 and self._ancho(valor, size_v, True) > ancho_v:
            size_v -= 1
        alto_v = size_v / 72 * 1.22
        self._texto(sh, ix, iy + 0.24, ancho_v, alto_v, valor, size_v, p['tinta'], cifra=True, anchor='t')
        if hay_tend:                           # la tendencia va a la derecha de la cifra, a su altura
            tx = ix + ancho_v + 0.14
            self.minilinea(s, tx, iy + 0.24 + alto_v * 0.18, ix + iw - tx, alto_v * 0.64, tendencia)
        yy = iy + 0.24 + alto_v + 0.04
        if delta is not None:
            if delta == 0:
                txt = 'Sin cambio' + (' ' + periodo if periodo else '')
                self._texto(sh, ix, yy, iw, 0.2, txt, 9, p['tinta2'])
            else:
                bueno = (delta > 0) == subir_es_bueno
                color = p['positivo'] if bueno else p['negativo']
                _triangulo(sh, ix + 0.05, yy + 0.1, 0.1, color, arriba=delta > 0)
                fd = formato_delta or (lambda d: pct(abs(d)))
                txt = fd(delta) + (' ' + periodo if periodo else '')
                self._texto(sh, ix + 0.16, yy, iw - 0.16, 0.2, self._recortar(txt, iw - 0.16, 9), 9, color, cifra=False)
        return g

    # ------------------------------------------------------------ 20. línea de tiempo
    def linea_tiempo(self, s, x, y, w, h, hitos, actual=None, size=9):
        """Hitos en una línea (oleadas de un lanzamiento, campañas). hitos = [(fecha, título, cifra|None)].
        Lo pasado en el color, el hito actual resaltado con anillo y lo que viene en gris."""
        p = self.p
        g = self._grupo(s, 'Gráfica: línea de tiempo')
        sh = g.shapes
        n = len(hitos)
        cy = y + h / 2
        actual = (n - 1) if actual is None else actual % n
        paso = w / n
        _filete(sh, x + paso / 2, cy, x + w - paso / 2, cy, p['rejilla'], grosor=1.5)
        if actual > 0:
            _filete(sh, x + paso / 2, cy, x + paso * (actual + 0.5), cy, p['medio'], grosor=1.5)
        for i, (fecha, titulo, cifra) in enumerate(hitos):
            hx = x + paso * (i + 0.5)
            if i < actual:
                color = p['medio']
            elif i == actual:
                color = p['primario']
            else:
                color = p['gris']
            if i == actual:
                _circulo(sh, hx, cy, 0.26, p['pista'])
            _circulo(sh, hx, cy, 0.14, color, anillo=p['fondo'])
            arriba = i % 2 == 0
            ancho = min(paso * 1.7, 2.2)
            bloque_y = (cy - 0.24 - 0.62) if arriba else (cy + 0.24)
            tinta = p['tinta'] if i <= actual else p['tinta3']
            self._texto(sh, hx - ancho / 2, bloque_y + (0.0 if arriba else 0.0), ancho, 0.18, fecha, size - 1, p['tinta2'], align='c',
                        anchor='b' if arriba else 't')
            self._texto(sh, hx - ancho / 2, bloque_y + 0.18, ancho, 0.22, self._recortar(titulo, ancho, size + 0.5), size + 0.5,
                        tinta, cifra=i == actual, align='c', anchor='t')
            if cifra:
                self._texto(sh, hx - ancho / 2, bloque_y + 0.4, ancho, 0.22, cifra, size, tinta, cifra=True, align='c', anchor='t')
        return g
