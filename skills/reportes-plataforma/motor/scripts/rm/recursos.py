# -*- coding: utf-8 -*-
"""Recursos graficos propios: set de iconos y la ilustracion de portada/cierre.

Todo se dibuja aqui con Pillow (no se descarga nada ni hay licencias de terceros):
  * Iconos: glifos solidos dibujados a 1024 px y reducidos a 256 px con antialias.
    Se guardan como mascara y se colorean al vuelo (blanco u oscuro segun el circulo
    de color donde van montados -> el motivo visual de todo el deck).
  * Ilustracion "Constancia medida" (ver references/filosofia_visual.md): reticula de
    puntos = personas; los puntos encendidos y los arcos de avance salen de los DATOS
    del mes (adopcion y proporcion de activos que finalizaron), asi que cada portada es
    distinta y quien conoce el reporte puede leerla.
"""
import hashlib
import math
import os
import random

from PIL import Image, ImageDraw

from .util import hex_rgb, mezcla, contraste

S = 1024          # lienzo de trabajo de los iconos
SALIDA = 256      # tamano final de los iconos


# ---------------------------------------------------------------------------
# Primitivas
# ---------------------------------------------------------------------------
def _linea(d, pts, w, fill=255):
    d.line(pts, fill=fill, width=w, joint='curve')
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=fill)


def _circ(d, cx, cy, r, fill=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)


def _anillo(d, cx, cy, r, w, fill=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=fill, width=w)


def _domo(d, cx, top, rw, rh, fill=255):
    """Mitad superior de una elipse: los hombros de una persona."""
    d.pieslice((cx - rw, top, cx + rw, top + 2 * rh), 180, 360, fill=fill)


def _persona(d, cx, cy_cabeza, r, rw, rh, sep, fill=255, halo=0):
    top = cy_cabeza + r + sep
    if halo:
        _circ(d, cx, cy_cabeza, r + halo, 0)
        _domo(d, cx, top - halo, rw + halo, rh + halo, 0)
    _circ(d, cx, cy_cabeza, r, fill)
    _domo(d, cx, top, rw, rh, fill)


# ---------------------------------------------------------------------------
# Glifos (mascaras 'L' de S x S)
# ---------------------------------------------------------------------------
def _g_usuarios(d):
    _persona(d, 290, 385, 92, 165, 175, 28)
    _persona(d, 734, 385, 92, 165, 175, 28)
    _persona(d, 512, 330, 128, 225, 235, 34, halo=34)


def _g_usuario_nuevo(d):
    _persona(d, 420, 345, 135, 245, 255, 36)
    _circ(d, 770, 330, 150, 0)
    _linea(d, [(770, 215), (770, 445)], 72)
    _linea(d, [(655, 330), (885, 330)], 72)


def _g_entrar(d):
    d.rounded_rectangle((560, 200, 820, 824), 80, outline=255, width=84)
    d.rectangle((520, 330, 700, 694), fill=0)
    _linea(d, [(190, 512), (560, 512)], 92)
    d.polygon([(520, 330), (730, 512), (520, 694)], fill=255)


def _g_libro(d):
    d.polygon([(150, 270), (486, 335), (486, 800), (150, 735)], fill=255)
    d.polygon([(538, 335), (874, 270), (874, 735), (538, 800)], fill=255)
    for y in (455, 555, 655):                       # renglones calados
        _linea(d, [(230, y - 40), (410, y)], 34, 0)
        _linea(d, [(614, y), (794, y - 40)], 34, 0)


def _g_check(d):
    _linea(d, [(235, 540), (425, 725), (800, 320)], 128)


def _g_reloj(d):
    _anillo(d, 512, 512, 330, 86)
    _linea(d, [(512, 512), (512, 300)], 80)
    _linea(d, [(512, 512), (665, 610)], 80)


def _g_trofeo(d):
    d.rectangle((300, 200, 724, 330), fill=255)
    d.pieslice((300, 60, 724, 600), 0, 180, fill=255)
    _linea(d, [(320, 255), (205, 255), (215, 385), (350, 470)], 58)
    _linea(d, [(704, 255), (819, 255), (809, 385), (674, 470)], 58)
    d.rectangle((467, 560, 557, 720), fill=255)
    d.rounded_rectangle((330, 710, 694, 815), 34, fill=255)
    _circ(d, 512, 350, 70, 0)                       # medallon calado


def _g_grafica(d):
    for x0, y0 in ((200, 560), (437, 400), (674, 220)):
        d.rounded_rectangle((x0, y0, x0 + 150, 820), 36, fill=255)


def _g_foco(d):
    _circ(d, 512, 410, 265)
    d.polygon([(372, 560), (652, 560), (620, 700), (404, 700)], fill=255)
    d.rounded_rectangle((398, 722, 626, 772), 25, fill=255)
    d.rounded_rectangle((430, 792, 594, 842), 25, fill=255)
    d.arc((330, 230, 560, 460), 180, 260, fill=0, width=46)   # brillo


def _g_bandera(d):
    _linea(d, [(270, 180), (270, 850)], 72)
    d.polygon([(300, 205), (820, 205), (700, 375), (820, 545), (300, 545)], fill=255)


def _g_alerta(d):
    pts = [(512, 170), (880, 820), (144, 820)]
    d.polygon(pts, fill=255)
    d.line(pts + [pts[0]], fill=255, width=70, joint='curve')
    for x, y in pts:
        _circ(d, x, y, 35)
    d.rounded_rectangle((474, 380, 550, 630), 38, fill=0)
    _circ(d, 512, 715, 46, 0)


def _g_portapapeles(d):
    d.rounded_rectangle((240, 200, 784, 870), 72, outline=255, width=72)
    d.rounded_rectangle((380, 140, 644, 280), 44, fill=255)
    for y, x1 in ((450, 664), (580, 664), (710, 560)):
        _linea(d, [(360, y), (x1, y)], 60)


def _g_tendencia(d):
    _linea(d, [(170, 740), (400, 500), (570, 640), (790, 380)], 92)
    d.polygon([(650, 330), (880, 285), (840, 515)], fill=255)


def _g_estrella(d):
    cx, cy, ro, ri = 512, 540, 390, 165
    pts = []
    for k in range(10):
        r = ro if k % 2 == 0 else ri
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=255)
    d.line(pts + [pts[0]], fill=255, width=40, joint='curve')


def _g_lupa(d):
    _anillo(d, 450, 450, 245, 86)
    _linea(d, [(632, 632), (830, 830)], 118)


def _g_calendario(d):
    d.rounded_rectangle((190, 250, 834, 850), 72, outline=255, width=70)
    d.rounded_rectangle((190, 250, 834, 430), 72, fill=255)
    d.rectangle((190, 360, 834, 430), fill=255)
    _linea(d, [(370, 170), (370, 300)], 72)
    _linea(d, [(654, 170), (654, 300)], 72)
    for i, x in enumerate((330, 512, 694)):
        for y in (560, 720):
            if not (i == 2 and y == 720):
                d.rounded_rectangle((x - 55, y - 45, x + 55, y + 45), 18, fill=255)


def _g_meta(d):
    _anillo(d, 512, 512, 330, 70)
    _anillo(d, 512, 512, 190, 70)
    _circ(d, 512, 512, 70)


GLIFOS = {
    'usuarios': _g_usuarios, 'usuario_nuevo': _g_usuario_nuevo, 'entrar': _g_entrar,
    'libro': _g_libro, 'check': _g_check, 'reloj': _g_reloj, 'trofeo': _g_trofeo,
    'grafica': _g_grafica, 'foco': _g_foco, 'bandera': _g_bandera, 'alerta': _g_alerta,
    'portapapeles': _g_portapapeles, 'tendencia': _g_tendencia, 'estrella': _g_estrella,
    'lupa': _g_lupa, 'calendario': _g_calendario, 'meta': _g_meta,
}


def mascara(nombre):
    img = Image.new('L', (S, S), 0)
    GLIFOS[nombre](ImageDraw.Draw(img))
    return img.resize((SALIDA, SALIDA), Image.LANCZOS)


def icono(nombre, color_hex, carpeta):
    """PNG del icono en el color pedido (se cachea por nombre+color)."""
    os.makedirs(carpeta, exist_ok=True)
    path = os.path.join(carpeta, 'ico_%s_%s.png' % (nombre, color_hex.upper()))
    if not os.path.exists(path):
        m = mascara(nombre)
        img = Image.new('RGBA', m.size, hex_rgb(color_hex) + (0,))
        img.putalpha(m)
        img.save(path)
    return path


def hoja_de_iconos(path, color='1E3C3C', fondo='FFFFFF'):
    """Muestra todos los iconos en una sola imagen (para revisarlos)."""
    n = len(GLIFOS)
    cols = 6
    filas = (n + cols - 1) // cols
    celda = 200
    img = Image.new('RGB', (cols * celda, filas * celda), hex_rgb(fondo))
    for k, nombre in enumerate(GLIFOS):
        m = mascara(nombre).resize((140, 140), Image.LANCZOS)
        capa = Image.new('RGB', m.size, hex_rgb(color))
        x, y = (k % cols) * celda + 30, (k // cols) * celda + 30
        img.paste(capa, (x, y), m)
    img.save(path)
    return path


# ---------------------------------------------------------------------------
# Ilustracion "Constancia medida"
# ---------------------------------------------------------------------------
def _semilla(*partes):
    return int(hashlib.md5('|'.join(str(p) for p in partes).encode('utf-8')).hexdigest()[:8], 16)


def ilustracion(path, primario, acento, avance_externo, avance_interno, semilla,
                ancho_in=5.9, alto_in=7.5, variante='portada', dpi=260, ss=2):
    """Composicion abstracta sobre fondo `primario`.

    avance_externo / avance_interno: fracciones 0..1 que dibujan los dos arcos de avance
    (en el reporte: adopcion del mes y proporcion de activos que finalizaron un curso)."""
    W, H = int(ancho_in * dpi), int(alto_in * dpi)
    w, h = W * ss, H * ss
    fondo = hex_rgb(primario)
    img = Image.new('RGB', (w, h), fondo)
    d = ImageDraw.Draw(img)
    rnd = random.Random(semilla)

    # acento que se lea sobre el fondo oscuro
    ac = acento
    for t in (0.0, 0.15, 0.3, 0.45, 0.6):
        ac = mezcla(acento, 'FFFFFF', t)
        if contraste(ac, primario) >= 3.2:
            break
    tenue = mezcla(primario, 'FFFFFF', 0.13)
    medio = mezcla(primario, 'FFFFFF', 0.26)
    ac_suave = mezcla(ac, primario, 0.45)

    u = w / 1000.0                                   # unidad relativa al ancho
    cx = w * (0.50 if variante == 'portada' else 0.42)
    cy = h * (0.52 if variante == 'portada' else 0.50)
    radios = [220 * u, 310 * u, 400 * u]
    banda = 22 * u                                   # aire alrededor de cada anillo

    # 1. reticula de puntos: cada punto es una persona. Ningun punto pisa un anillo.
    paso = 60 * u
    nx = int((w - 80 * u) / paso) + 1
    ny = int((h - 80 * u) / paso) + 1
    ox = (w - (nx - 1) * paso) / 2
    oy = (h - (ny - 1) * paso) / 2
    puntos = []
    for j in range(ny):
        for i in range(nx):
            x, y = ox + i * paso, oy + j * paso
            dist = math.hypot(x - cx, y - cy)
            en_marcas = abs(dist - (radios[2] + 36 * u)) < 20 * u
            if any(abs(dist - r) < banda for r in radios) or dist < 40 * u or en_marcas:
                continue
            puntos.append((x, y, dist))
    rmax = max(p[2] for p in puntos)

    # 2. puntos encendidos: tantos como marca la adopcion, mas densos hacia el centro
    objetivo = int(len(puntos) * max(0.04, min(avance_externo, 1.0)) * 0.42)
    pesos = [(1 - p[2] / rmax) ** 2.6 + rnd.random() * 0.12 for p in puntos]
    encendidos = set(sorted(range(len(puntos)), key=lambda k: -pesos[k])[:objetivo])
    for k, (x, y, dist) in enumerate(puntos):
        if k in encendidos:
            _circ(d, x, y, 7.5 * u, hex_rgb(ac if dist < radios[1] or rnd.random() < 0.5 else ac_suave))
        else:
            _circ(d, x, y, 2.6 * u, hex_rgb(tenue))

    # 3. anillos de referencia, marcas cada 2.5% y arcos de avance
    for r in radios:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=hex_rgb(medio), width=max(2, int(2.2 * u)))
    r_ext = radios[2]
    for k in range(40):
        a = -math.pi / 2 + k * 2 * math.pi / 40
        largo = (20 if k % 4 == 0 else 9) * u
        r1 = r_ext + 26 * u
        d.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                (cx + (r1 + largo) * math.cos(a), cy + (r1 + largo) * math.sin(a))],
               fill=hex_rgb(medio), width=max(2, int(2.2 * u)))

    def arco(r, frac, grosor, color):
        frac = max(0.02, min(frac, 1.0))
        bbox = (cx - r - grosor / 2 + 1, cy - r - grosor / 2 + 1, cx + r + grosor / 2, cy + r + grosor / 2)
        d.arc(bbox, -90, -90 + 360 * frac, fill=hex_rgb(color), width=int(grosor))
        for ang in (-90, -90 + 360 * frac):        # extremos redondeados
            t = math.radians(ang)
            _circ(d, cx + r * math.cos(t), cy + r * math.sin(t), grosor / 2, hex_rgb(color))
    arco(radios[2], avance_externo, 16 * u, ac)
    arco(radios[1], avance_interno, 16 * u, ac_suave)
    _circ(d, cx, cy, 10 * u, hex_rgb(ac))

    img = img.resize((W, H), Image.LANCZOS)
    img.save(path, dpi=(dpi, dpi))
    return path
