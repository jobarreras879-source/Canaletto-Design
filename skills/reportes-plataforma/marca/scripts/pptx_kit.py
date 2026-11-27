# -*- coding: utf-8 -*-
"""Piezas de dibujo para decks python-pptx de 10 x 5.625 in (16:9).

Salen de los decks que mejor quedaron (Cliente C, Cliente I y Cliente E, sept/2026) y del informe de lanzamiento de Cliente H
(oct/2026: degradado, paralelogramo, filete sin sombra, polilinea, punto, foto con corte diagonal y marca de agua). Uso:

    import sys; sys.path.insert(0, r'<skill>\\marca\\scripts')
    from pptx_kit import Kit
    kit = Kit(fuente='Segoe UI', fuente_negrita='Segoe UI Semibold', color_texto='1E2A23',
              recursos=r'<proyecto>\\<Cliente>\\recursos_marca\\deck')
    prs = kit.presentacion()
    s = kit.nueva(prs, 'FFFFFF')
    kit.forma(s, 0, 0, 0.16, 5.625, '00833E')
    kit.texto(s, 0.55, 0.6, 7, 0.5, 'Titulo', 23, True)

Los colores se pasan como 'RRGGBB' o RGBColor. Todas las medidas en pulgadas.
"""
import os

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ANCHO, ALTO = 10.0, 5.625
MARGEN_IZQ, MARGEN_DER = 0.45, 9.55   # nada de contenido fuera de estos bordes


def rgb(c):
    if c is None or isinstance(c, RGBColor):
        return c
    c = c.lstrip('#')
    return RGBColor(int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


class Kit:
    def __init__(self, fuente='Calibri', fuente_negrita=None, color_texto='2B2B2B', recursos=None, tmp=None):
        self.f = fuente
        self.fb = fuente_negrita          # p. ej. 'Segoe UI Semibold'; si es None se usa bold=True
        self.tinta = rgb(color_texto)
        self.recursos = recursos
        self.tmp = tmp or (os.path.join(recursos, '_tmp') if recursos else None)

    # ------------------------------------------------------------ basico
    def presentacion(self):
        prs = Presentation()
        prs.slide_width, prs.slide_height = Inches(ANCHO), Inches(ALTO)
        return prs

    def nueva(self, prs, fondo='FFFFFF'):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = rgb(fondo)
        return s

    def forma(self, s, x, y, w, h, fill, linea=None, radio=None, tipo=None, grosor=0.75, alpha=None):
        """Rectangulo (o redondeado si radio, en pulgadas). alpha 0-100 = opacidad del relleno."""
        t = tipo or (MSO_SHAPE.ROUNDED_RECTANGLE if radio else MSO_SHAPE.RECTANGLE)
        sh = s.shapes.add_shape(t, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        if radio and t == MSO_SHAPE.ROUNDED_RECTANGLE:
            sh.adjustments[0] = min(0.5, radio / min(w, h))
        if fill is None:
            sh.fill.background()
        else:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill)
            if alpha is not None:
                el = sh.fill.fore_color._xFill.find(qn('a:srgbClr'))
                el.append(el.makeelement(qn('a:alpha'), {'val': str(int(alpha * 1000))}))
        if linea is None:
            sh.line.fill.background()
        else:
            sh.line.color.rgb = rgb(linea)
            sh.line.width = Pt(grosor)
        return sh

    def circulo(self, s, x, y, d, fill):
        return self.forma(s, x, y, d, d, fill, tipo=MSO_SHAPE.OVAL)

    def texto(self, s, x, y, w, h, contenido, size=11, bold=False, color=None, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, fuente=None, interlineado=None, spc=None):
        """contenido: str | [parrafos] | parrafo = [(texto, bold, color), ...] para mezclar estilos."""
        color = rgb(color) or self.tinta
        if isinstance(contenido, str):
            contenido = [contenido]
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for i, par in enumerate(contenido):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            if interlineado:
                p.line_spacing = interlineado
            for txt, b, col in (par if isinstance(par, list) else [(par, bold, color)]):
                r = p.add_run()
                r.text = txt
                if b and self.fb:
                    r.font.name, r.font.bold = self.fb, False
                else:
                    r.font.name, r.font.bold = fuente or self.f, b
                r.font.size = Pt(size)
                r.font.color.rgb = rgb(col) or color
                if spc:
                    r.font._rPr.set('spc', str(spc))
        return tb

    def pildora(self, s, x, y, txt, fill, color=None, size=8.5, alto=0.27, ancho=None, spc=60):
        """Etiqueta en forma de boton redondeado. Devuelve el ancho usado."""
        ancho = ancho or (0.30 + len(txt) * size * 0.0098)
        self.forma(s, x, y, ancho, alto, fill, radio=alto / 2)
        self.texto(s, x, y, ancho, alto, txt, size, True, color, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, spc=spc)
        return ancho

    def bloque_resaltado(self, s, x, y, palabra, fill, color=None, size=18, alto=0.46, por_letra=0.185):
        """Palabra en negrita sobre bloque de color (titulo estilo Cliente I "How we can / HELP")."""
        ancho = 0.34 + len(palabra) * por_letra * size / 18
        self.forma(s, x, y, ancho, alto, fill)
        self.texto(s, x, y, ancho, alto, palabra, size, True, color, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        return ancho

    # ------------------------------------------------------------ imagenes
    def ruta(self, nombre):
        if os.path.isabs(nombre) or not self.recursos:
            return nombre
        return os.path.join(self.recursos, nombre if os.path.splitext(nombre)[1] else nombre + '.png')

    def imagen(self, s, nombre, x, y, alto=None, ancho=None, derecha=None):
        """Por alto o por ancho manteniendo proporcion; derecha=X alinea el borde derecho a X."""
        ruta = self.ruta(nombre)
        if not os.path.exists(ruta):
            return None
        w_px, h_px = Image.open(ruta).size
        if alto is not None:
            ancho = alto * w_px / h_px
        else:
            alto = ancho * h_px / w_px
        if derecha is not None:
            x = derecha - ancho
        return s.shapes.add_picture(ruta, Inches(x), Inches(y), Inches(ancho), Inches(alto))

    def imagen_contenida(self, s, nombre, x, y, w, h):
        """La imagen completa dentro del hueco, centrada (object-fit: contain)."""
        ruta = self.ruta(nombre)
        iw, ih = Image.open(ruta).size
        e = min(w / iw, h / ih)
        return s.shapes.add_picture(ruta, Inches(x + (w - iw * e) / 2), Inches(y + (h - ih * e) / 2),
                                    Inches(iw * e), Inches(ih * e))

    def foto_cubierta(self, s, nombre, x, y, w, h, foco_x=0.5, foco_y=0.5):
        """Recorta la foto al aspecto del hueco (object-fit: cover) y la inserta."""
        ruta = self.ruta(nombre)
        im = Image.open(ruta).convert('RGB')
        iw, ih = im.size
        obj = w / h
        if iw / ih > obj:
            nw = int(ih * obj)
            x0 = int(max(0, min(iw - nw, foco_x * iw - nw / 2)))
            im = im.crop((x0, 0, x0 + nw, ih))
        else:
            nh = int(iw / obj)
            y0 = int(max(0, min(ih - nh, foco_y * ih - nh / 2)))
            im = im.crop((0, y0, iw, y0 + nh))
        im.thumbnail((1800, 1800))
        os.makedirs(self.tmp, exist_ok=True)
        out = os.path.join(self.tmp, 'cover_%s_%d_%d.jpg' % (os.path.splitext(os.path.basename(ruta))[0],
                                                             w * 100, h * 100))
        im.save(out, quality=88)
        return s.shapes.add_picture(out, Inches(x), Inches(y), Inches(w), Inches(h))

    def marco_captura(self, s, nombre, x, y, w, h, fondo='F4F6F5', pie='Imagen: talentlms.com', color_pie='5E6A63'):
        """Captura de producto dentro de un panel redondeado con credito al pie."""
        self.forma(s, x, y, w, h, fondo, radio=0.16)
        self.imagen_contenida(s, nombre, x + 0.16, y + 0.16, w - 0.32, h - 0.42)
        if pie:
            self.texto(s, x, y + h - 0.24, w - 0.16, 0.18, pie, 7, False, color_pie, PP_ALIGN.RIGHT)

    # ------------------------------------------------------------ datos
    def barra_pct(self, s, x, y, w, pct, alto=0.11, colores=('00833E', 'E0C21F', 'D96C4F'), umbral=(0.5, 0.3),
                  fondo='F4F6F5'):
        """Barra de porcentaje con semaforo (>= umbral[0], >= umbral[1], resto)."""
        self.forma(s, x, y, w, alto, fondo, radio=alto / 2)
        color = colores[0] if pct >= umbral[0] else (colores[1] if pct >= umbral[1] else colores[2])
        if pct > 0:
            self.forma(s, x, y, max(alto, w * pct), alto, color, radio=alto / 2)

    def tarjeta_kpi(self, s, x, y, w, h, valor, etiqueta, sub=None, fondo='E7F4EC', c_valor='005E2C',
                    c_etiqueta=None, c_sub='5E6A63', size_valor=28, radio=0.12, borde=None):
        self.forma(s, x, y, w, h, fondo, borde, radio=radio)
        self.texto(s, x + 0.20, y + 0.09, w - 0.30, 0.52, valor, size_valor, True, c_valor)
        self.texto(s, x + 0.20, y + 0.62, w - 0.30, 0.22, etiqueta, 10.5, True, c_etiqueta)
        if sub:
            self.texto(s, x + 0.20, y + 0.85, w - 0.30, 0.22, sub, 8.5, False, c_sub)

    # ------------------------------------------------------------ piezas del deck de Cliente H (oct/2026)
    def degradado(self, sh, c1, c2, angulo=0):
        """Relleno lineal de c1 a c2 (angulo 0 = izquierda a derecha, 90 = arriba a abajo)."""
        f = sh.fill
        f.gradient()
        f.gradient_angle = angulo
        st = f.gradient_stops
        st[0].color.rgb, st[0].position = rgb(c1), 0.0
        st[1].color.rgb, st[1].position = rgb(c2), 1.0
        return sh

    def paralelogramo(self, s, x, y, w, h, fill, fill2=None, inclinacion=0.45):
        """Paralelogramo inclinado como "/" (etiqueta de seccion, vineta, franja). Con fill2 lleva degradado.

        inclinacion: desplazamiento horizontal como fraccion del lado menor (ajuste de PowerPoint)."""
        sh = s.shapes.add_shape(MSO_SHAPE.PARALLELOGRAM, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.shadow.inherit = False
        sh.adjustments[0] = inclinacion
        sh.line.fill.background()
        if fill2:
            self.degradado(sh, fill, fill2)
        else:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(fill)
        return sh

    def filete(self, s, x1, y1, x2, y2, color='E2E6E8', grosor=0.75):
        """Linea fina. Horizontal o vertical se dibuja como rectangulo: el conector de python-pptx toma la
        sombra del tema y se ve gruesa en el render. Solo las diagonales usan conector."""
        g = grosor / 72.0
        if abs(y1 - y2) < 1e-6:
            return self.forma(s, min(x1, x2), y1 - g / 2, abs(x2 - x1), g, color)
        if abs(x1 - x2) < 1e-6:
            return self.forma(s, x1 - g / 2, min(y1, y2), g, abs(y2 - y1), color)
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
        c.line.color.rgb = rgb(color)
        c.line.width = Pt(grosor)
        return c

    def polilinea(self, s, puntos, color, grosor=2.0, relleno=None, alpha=None, cerrar=False):
        """Serie de datos dibujada a mano: puntos [(x, y), ...] en pulgadas. Linea de 2 pt con uniones redondas,
        o poligono con relleno translucido (alpha 0-100), p. ej. el area entre dos curvas acumuladas."""
        pts = [(int(Inches(px)), int(Inches(py))) for px, py in puntos]
        b = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=1.0)
        b.add_line_segments(pts[1:], close=cerrar)
        sh = b.convert_to_shape()
        sh.shadow.inherit = False
        if relleno:
            sh.fill.solid()
            sh.fill.fore_color.rgb = rgb(relleno)
            if alpha is not None:
                el = sh.fill.fore_color._xFill.find(qn('a:srgbClr'))
                el.append(el.makeelement(qn('a:alpha'), {'val': str(int(alpha * 1000))}))
        else:
            sh.fill.background()
        if color:
            sh.line.color.rgb = rgb(color)
            sh.line.width = Pt(grosor)
            ln = sh.line._get_or_add_ln()
            ln.set('cap', 'rnd')
            ln.append(ln.makeelement(qn('a:round'), {}))
        else:
            sh.line.fill.background()
        return sh

    def punto(self, s, x, y, d, color, anillo='FFFFFF'):
        """Marcador centrado en (x, y) con anillo del color del fondo (asi se lee sobre las lineas)."""
        c = self.circulo(s, x - d / 2, y - d / 2, d, color)
        c.line.color.rgb = rgb(anillo)
        c.line.width = Pt(1.5)
        return c

    def foto_diagonal(self, s, nombre, x, y, w, h, lado='izq', incl=1.0, banda=0.0, hueco=0.0, foco=(0.5, 0.5),
                      fondo='FFFFFF', colores_banda=('F7A21B', 'F2530A'), dpi=200):
        """Foto recortada al hueco con un borde en diagonal y, opcional, una franja en degradado junto al corte.

        lado: 'izq' (borde izquierdo inclinado /), 'der' (borde derecho /) o 'abajo' (borde inferior que sube a la
        derecha). incl: cuanto se desplaza el corte, en pulgadas. banda/hueco: ancho de la franja de color y del
        espacio entre franja y foto. fondo: color de la diapositiva debajo (la imagen se guarda en JPG, sin alfa,
        para que el deck pese poco). Los bordes se suavizan dibujando la mascara al triple y reduciendo."""
        W, H = int(w * dpi), int(h * dpi)
        im = Image.open(self.ruta(nombre)).convert('RGB')
        iw, ih = im.size
        if iw / ih > W / H:
            nw = int(ih * W / H)
            x0 = int(max(0, min(iw - nw, foco[0] * iw - nw / 2)))
            im = im.crop((x0, 0, x0 + nw, ih))
        else:
            nh = int(iw * H / W)
            y0 = int(max(0, min(ih - nh, foco[1] * ih - nh / 2)))
            im = im.crop((0, y0, iw, y0 + nh))
        im = im.resize((W, H), Image.LANCZOS)
        S = 3
        I, B, G, WS, HS = incl * dpi * S, banda * dpi * S, hueco * dpi * S, W * S, H * S
        if lado == 'izq':
            p_foto, p_banda = [(I + B + G, 0), (WS, 0), (WS, HS), (B + G, HS)], [(I, 0), (I + B, 0), (B, HS), (0, HS)]
        elif lado == 'der':
            p_foto = [(0, 0), (WS - B - G, 0), (WS - B - G - I, HS), (0, HS)]
            p_banda = [(WS - B, 0), (WS, 0), (WS - I, HS), (WS - I - B, HS)]
        else:
            p_foto = [(0, 0), (WS, 0), (WS, HS - I - B - G), (0, HS - B - G)]
            p_banda = [(0, HS - B), (WS, HS - I - B), (WS, HS - I), (0, HS)]

        def mascara(poly):
            m = Image.new('L', (WS, HS), 0)
            ImageDraw.Draw(m).polygon(poly, fill=255)
            return m.resize((W, H), Image.LANCZOS)

        lienzo = Image.new('RGB', (W, H), tuple(rgb(fondo)))
        lienzo.paste(im, (0, 0), mascara(p_foto))
        if banda:
            lienzo.paste(_gradiente(W, H, colores_banda[0], colores_banda[1], vertical=(lado != 'abajo')), (0, 0),
                         mascara(p_banda))
        os.makedirs(self.tmp, exist_ok=True)
        out = os.path.join(self.tmp, 'diag_%s_%s_%d_%d_%s.jpg' % (os.path.splitext(os.path.basename(nombre))[0], lado,
                                                                  w * 100, h * 100, str(fondo).lstrip('#')))
        lienzo.save(out, quality=90)
        return s.shapes.add_picture(out, Inches(x), Inches(y), Inches(w), Inches(h))

    def marca_agua(self, nombre, opacidad=0.07):
        """Ruta a una copia del PNG con la opacidad indicada (python-pptx no maneja la transparencia de imagenes).
        Uso: kit.imagen(s, kit.marca_agua('simbolo_blanco.png', 0.07), x, y, alto=0.6)."""
        im = Image.open(self.ruta(nombre)).convert('RGBA')
        im.putalpha(im.getchannel('A').point(lambda v: int(v * opacidad)))
        os.makedirs(self.tmp, exist_ok=True)
        out = os.path.join(self.tmp, 'agua_%s_%d.png' % (os.path.splitext(os.path.basename(nombre))[0], int(opacidad * 100)))
        im.save(out)
        return out


def _gradiente(w, h, c1, c2, vertical=True):
    """Imagen RGB de w x h con un degradado lineal de c1 a c2."""
    a, b = rgb(c1), rgb(c2)
    n = h if vertical else w
    tira = Image.new('RGB', (1, n) if vertical else (n, 1))
    px = tira.load()
    for i in range(n):
        t = i / max(1, n - 1)
        px[(0, i) if vertical else (i, 0)] = tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))
    return tira.resize((w, h))


def fila_de_tarjetas(n, x0=MARGEN_IZQ, x1=MARGEN_DER, hueco=0.14):
    """Posiciones x y ancho para n tarjetas que llenan exactamente el ancho util."""
    w = (x1 - x0 - hueco * (n - 1)) / n
    return [(x0 + i * (w + hueco), w) for i in range(n)]
