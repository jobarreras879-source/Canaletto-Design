# -*- coding: utf-8 -*-
"""Sistema de diseno del deck: paleta derivada por cliente + componentes python-pptx.

Reglas visuales (de la skill pptx y dataviz, ver references/diseno.md):
  * Motivo unico: icono blanco (u oscuro) dentro de un circulo del color de acento.
  * Sin lineas bajo titulos, sin franjas de color en bordes de tarjetas, sin barras de
    encabezado/pie a todo el ancho. Las tarjetas se separan con fondo y borde fino.
  * "Sandwich": portada y cierre oscuros (color primario), contenido claro.
  * Color con funcion: acento = identidad/serie; verde/rojo solo para subio/bajo y siempre
    con flecha + texto (nunca color solo). El texto va en tintas de texto, no en el color
    de la serie.
  * Calibri en todo (fuente segura: se ve igual en cualquier PowerPoint).
"""
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from . import recursos
from .util import contraste, mezcla, oscurecer_hasta, tinta_icono, tinta_sobre

FUENTE = 'Calibri'
ANCHO, ALTO = 13.333, 7.5
MARGEN = 0.6


class Paleta:
    def __init__(self, colores):
        p = colores['primario'].upper()
        a = colores['acento'].upper()
        self.primario, self.acento = p, a
        self.destacado = (colores.get('destacado') or a).upper()
        self.fondo = mezcla(p, 'FFFFFF', 0.955)
        self.tarjeta = 'FFFFFF'
        self.tarjeta2 = mezcla(p, 'FFFFFF', 0.972)
        self.borde = mezcla(p, 'FFFFFF', 0.86)
        self.pista = mezcla(p, 'FFFFFF', 0.91)
        self.titulo = p if contraste(p, 'FFFFFF') >= 7 else oscurecer_hasta(p, 'FFFFFF', 7)
        self.texto = '374151'
        self.suave = '6B7280'
        self.acento_txt = oscurecer_hasta(a, 'FFFFFF', 4.5)
        self.serie = a
        self.serie_ant = mezcla(a, 'FFFFFF', 0.55)
        self.tinta_acento = tinta_sobre(a)
        self.lectura_bg = mezcla(a, 'FFFFFF', 0.93)
        self.lectura_borde = mezcla(a, 'FFFFFF', 0.75)
        # sobre fondo primario (portada / cierre)
        self.sobre_p = 'FFFFFF'
        self.sobre_p2 = mezcla(p, 'FFFFFF', 0.74)
        ac = a
        for t in (0.0, 0.15, 0.3, 0.45, 0.6):
            ac = mezcla(a, 'FFFFFF', t)
            if contraste(ac, p) >= 3.2:
                break
        self.acento_sobre_p = ac
        # estado (reservados: nunca se usan como color de serie)
        self.bueno, self.bueno_bg = '15803D', 'E6F4EA'
        self.malo, self.malo_bg = 'C0392B', 'FBEAEA'
        self.neutro_bg = mezcla(p, 'FFFFFF', 0.92)


def rgb(h):
    return RGBColor.from_string(h.upper())


# ---------------------------------------------------------------------------
# Primitivas
# ---------------------------------------------------------------------------
def nueva(prs, fondo):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = rgb(fondo)
    return s


def caja(s, x, y, w, h, fill=None, linea=None, forma=MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.07,
         grosor=0.75):
    sh = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radio
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(fill)
    if linea is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = rgb(linea)
        sh.line.width = Pt(grosor)
    sh.shadow.inherit = False
    if sh.has_text_frame:
        sh.text_frame.text = ''
    return sh


def texto(s, x, y, w, h, contenido, size=12, bold=False, color='374151', align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, interlineado=None, italic=False, espacio_despues=0):
    """contenido: str (\\n = parrafo) o lista de parrafos; cada parrafo puede ser str o
    lista de tramos (texto, {bold, color, size})."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafos = contenido if isinstance(contenido, list) else str(contenido).split('\n')
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if interlineado:
            p.line_spacing = interlineado
        if espacio_despues:
            p.space_after = Pt(espacio_despues)
        tramos = par if isinstance(par, list) else [(par, {})]
        for t, st in tramos:
            r = p.add_run()
            r.text = str(t)
            r.font.name = FUENTE
            r.font.size = Pt(st.get('size', size))
            r.font.bold = st.get('bold', bold)
            r.font.italic = st.get('italic', italic)
            r.font.color.rgb = rgb(st.get('color', color))
    return tb


def icono_circulo(s, pal, carpeta, nombre, x, y, d, fill=None):
    """El motivo del deck: glifo centrado en un circulo de color."""
    fill = fill or pal.acento
    caja(s, x, y, d, d, fill, forma=MSO_SHAPE.OVAL)
    g = d * 0.56
    path = recursos.icono(nombre, tinta_icono(fill), carpeta)
    s.shapes.add_picture(path, Inches(x + (d - g) / 2), Inches(y + (d - g) / 2), Inches(g), Inches(g))


def corta(t, n):
    t = ' '.join(str(t).split())
    return t if len(t) <= n else t[:n - 1].rstrip() + '…'


_MINUSCULAS = {'de', 'del', 'la', 'las', 'los', 'y', 'e', 'da', 'do', 'van', 'von'}


def nombre_propio(t):
    pal = str(t).split()
    if not pal or not str(t).isupper():
        return ' '.join(pal)
    return ' '.join(w.lower() if (i and w.lower() in _MINUSCULAS) else w.capitalize()
                    for i, w in enumerate(pal))


# ---------------------------------------------------------------------------
# Marco de las diapositivas de contenido
# ---------------------------------------------------------------------------
def encabezado(s, pal, carpeta, icono, kicker, titulo):
    icono_circulo(s, pal, carpeta, icono, MARGEN, 0.46, 0.66)
    texto(s, MARGEN + 0.86, 0.44, 10.5, 0.26, kicker.upper(), 10.5, True, pal.acento_txt)
    texto(s, MARGEN + 0.86, 0.68, 11.2, 0.6, titulo, 28 if len(titulo) <= 52 else 24, True, pal.titulo)


def pie(s, pal, izquierda, n, total):
    texto(s, MARGEN, 7.02, 9.0, 0.25, izquierda, 9, False, pal.suave)
    texto(s, ANCHO - MARGEN - 1.2, 7.02, 1.2, 0.25, '%d / %d' % (n, total), 9, False, pal.suave,
          PP_ALIGN.RIGHT)


def tarjeta(s, pal, x, y, w, h, fill=None):
    return caja(s, x, y, w, h, fill or pal.tarjeta, pal.borde)


def panel(s, pal, carpeta, x, y, w, h, titulo, icono=None, fill=None, borde=None):
    caja(s, x, y, w, h, fill or pal.tarjeta, borde or pal.borde)
    tx = x + 0.3
    if icono:
        icono_circulo(s, pal, carpeta, icono, x + 0.28, y + 0.24, 0.4)
        tx = x + 0.82
    texto(s, tx, y + 0.28, w - (tx - x) - 0.3, 0.32, titulo, 13.5, True, pal.titulo,
          anchor=MSO_ANCHOR.MIDDLE)


def chip(s, pal, x, y, w, h, valor_rel, periodo, sube_es_bueno=True, size=10):
    """Chip de variacion: flecha + % + periodo. Color solo acompana a la flecha y el texto."""
    if valor_rel is None:
        return
    if abs(valor_rel) < 0.005:
        fg, bg, txt = pal.suave, pal.neutro_bg, '= igual que %s' % periodo
    else:
        sube = valor_rel > 0
        bueno = sube == sube_es_bueno
        fg, bg = (pal.bueno, pal.bueno_bg) if bueno else (pal.malo, pal.malo_bg)
        txt = '%s %.0f%% vs. %s' % ('▲' if sube else '▼', abs(valor_rel) * 100, periodo)
    caja(s, x, y, w, h, bg, radio=0.5)
    texto(s, x, y, w, h, txt, size, True, fg, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def tile(s, pal, carpeta, x, y, w, h, valor, etiqueta, icono=None, var=None, periodo='',
         nota=None, medidor=None):
    tarjeta(s, pal, x, y, w, h)
    if icono:
        icono_circulo(s, pal, carpeta, icono, x + 0.3, y + 0.3, 0.52)
    texto(s, x + 0.3, y + 0.92, w - 0.6, 0.55, valor, 32, True, pal.titulo, anchor=MSO_ANCHOR.MIDDLE)
    texto(s, x + 0.3, y + 1.47, w - 0.6, 0.3, etiqueta, 12.5, False, pal.texto)
    yb = y + 1.88
    if medidor is not None:
        if nota:
            texto(s, x + 0.3, yb, w - 0.6, 0.24, nota, 10, False, pal.suave)
        medidor_barra(s, pal, x + 0.3, yb + 0.3, w - 0.6, medidor)
    elif var is not None:
        chip(s, pal, x + 0.3, yb, 2.3, 0.32, var, periodo)
    elif nota:
        texto(s, x + 0.3, yb, w - 0.6, 0.32, nota, 10, False, pal.suave, anchor=MSO_ANCHOR.MIDDLE)


def mini_tile(s, pal, x, y, w, h, valor, etiqueta, var=None, periodo=''):
    """Alto recomendado 1.25: valor / etiqueta / chip de variacion (si hay)."""
    tarjeta(s, pal, x, y, w, h)
    texto(s, x + 0.25, y + 0.12, w - 0.5, 0.48, valor, 24, True, pal.titulo, anchor=MSO_ANCHOR.MIDDLE)
    texto(s, x + 0.25, y + 0.6, w - 0.5, 0.26, etiqueta, 11, False, pal.texto)
    if var is not None:
        chip(s, pal, x + 0.25, y + 0.9, min(2.0, w - 0.5), 0.26, var, periodo, size=9)


def medidor_barra(s, pal, x, y, w, frac, alto=0.16, color=None):
    caja(s, x, y, w, alto, pal.pista, radio=0.5)
    f = max(0.0, min(frac or 0, 1.0))
    if f > 0:
        caja(s, x, y, max(w * f, alto), alto, color or pal.serie, radio=0.5)


def barra_fila(s, pal, x, y, w_etq, w_barra, valor, total, etiqueta, valor_txt, color=None):
    """etiqueta | barra proporcional | valor | % del total."""
    texto(s, x, y, w_etq, 0.34, etiqueta, 12, False, pal.texto, anchor=MSO_ANCHOR.MIDDLE)
    frac = valor / float(total) if total else 0
    bx = x + w_etq + 0.15
    caja(s, bx, y + 0.04, w_barra, 0.26, pal.pista, radio=0.5)
    if frac > 0:
        caja(s, bx, y + 0.04, max(w_barra * min(frac, 1), 0.26), 0.26, color or pal.serie, radio=0.5)
    texto(s, bx + w_barra + 0.15, y, 0.9, 0.34, valor_txt, 14, True, pal.titulo, PP_ALIGN.RIGHT,
          MSO_ANCHOR.MIDDLE)
    texto(s, bx + w_barra + 1.12, y, 0.7, 0.34, '%.0f%%' % (frac * 100), 11, False, pal.suave,
          anchor=MSO_ANCHOR.MIDDLE)


def alto_texto(t, ancho_in, size=12, interlineado=1.1):
    """Estimacion del alto (pulgadas) de un texto en Calibri: sirve para apilar sin encimar."""
    por_linea = max(8, int(ancho_in * 120.0 / size))
    lineas = 0
    for par in str(t).split('\n'):
        lineas += max(1, -(-len(par) // por_linea))
    return lineas * size * interlineado * 1.2 / 72.0


def lectura(s, pal, carpeta, x, y, w, h, vinetas, titulo='Lectura del mes'):
    panel(s, pal, carpeta, x, y, w, h, titulo, 'lupa', fill=pal.lectura_bg, borde=pal.lectura_borde)
    ty = y + 0.9
    for v in vinetas:
        alto = alto_texto(v, w - 0.9)
        if ty + alto > y + h - 0.15:
            break
        caja(s, x + 0.34, ty + 0.09, 0.1, 0.1, pal.acento, forma=MSO_SHAPE.OVAL)
        texto(s, x + 0.58, ty, w - 0.9, alto + 0.05, v, 12, False, pal.texto, interlineado=1.1)
        ty += alto + 0.22


def ranking(s, pal, x, y, w, filas, fmt=lambda v: str(v), max_chars=None):
    """Filas numeradas: insignia | nombre | mini barra | valor. Top 3 en color de acento."""
    if not filas:
        texto(s, x, y, w, 0.4, 'Sin datos este mes.', 12, False, pal.suave)
        return
    tope = max(v for _, v in filas) or 1
    alto = 0.40
    max_chars = max_chars or int((w - 2.25) * 11.5)
    for i, (nombre, v) in enumerate(filas, 1):
        yy = y + (i - 1) * alto
        if i % 2 == 1:
            caja(s, x - 0.12, yy - 0.03, w + 0.24, alto - 0.02, pal.tarjeta2, forma=MSO_SHAPE.RECTANGLE)
        fill = pal.acento if i <= 3 else pal.pista
        caja(s, x, yy + 0.05, 0.3, 0.3, fill, forma=MSO_SHAPE.OVAL)
        texto(s, x, yy + 0.05, 0.3, 0.3, str(i), 10, True, tinta_sobre(fill), PP_ALIGN.CENTER,
              MSO_ANCHOR.MIDDLE)
        texto(s, x + 0.45, yy, w - 2.25, 0.4, corta(nombre, max_chars), 11.5, False, pal.texto,
              anchor=MSO_ANCHOR.MIDDLE)
        bw = 0.95 * v / tope
        caja(s, x + w - 1.65, yy + 0.15, 0.95, 0.1, pal.pista, radio=0.5)
        caja(s, x + w - 1.65, yy + 0.15, max(bw, 0.1), 0.1, pal.serie, radio=0.5)
        texto(s, x + w - 0.6, yy, 0.6, 0.4, fmt(v), 12.5, True, pal.titulo, PP_ALIGN.RIGHT,
              MSO_ANCHOR.MIDDLE)


def grafica_barras(s, pal, x, y, w, h, categorias, valores, formato='0', max_chars=42, color=None):
    """Barras horizontales nativas (editables en PowerPoint), primera categoria arriba."""
    cd = CategoryChartData()
    cd.categories = [corta(c, max_chars) for c in categorias]
    cd.add_series('Serie', valores)
    gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w),
                            Inches(h), cd)
    ch = gf.chart
    ch.has_title = False
    ch.has_legend = False
    ch.font.name = FUENTE
    pl = ch.plots[0]
    pl.gap_width = 55
    pl.vary_by_categories = False
    se = pl.series[0]
    se.format.fill.solid()
    se.format.fill.fore_color.rgb = rgb(color or pal.serie)
    se.format.line.fill.background()
    pl.has_data_labels = True
    dl = pl.data_labels
    dl.font.size = Pt(10.5)
    dl.font.bold = True
    dl.font.name = FUENTE
    dl.font.color.rgb = rgb(pal.titulo)
    dl.number_format = formato
    dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    cat = ch.category_axis
    cat.reverse_order = True
    cat.has_major_gridlines = False
    cat.format.line.color.rgb = rgb(pal.borde)
    cat.tick_labels.font.size = Pt(10.5)
    cat.tick_labels.font.name = FUENTE
    cat.tick_labels.font.color.rgb = rgb(pal.texto)
    val = ch.value_axis
    val.has_major_gridlines = False
    val.visible = False
    val.minimum_scale = 0
    if valores:
        val.maximum_scale = max(valores) * 1.18 or 1
    return ch

