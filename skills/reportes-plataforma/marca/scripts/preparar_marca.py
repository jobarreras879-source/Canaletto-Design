# -*- coding: utf-8 -*-
"""Arreglos de imagen que se repiten al preparar recursos de marca para un deck.

    python preparar_marca.py recortar entrada.png salida.png [--max 700]
    python preparar_marca.py circulo logo.png salida.png [--max 900]       # logo redondo, fondo transparente
    python preparar_marca.py svg_color logo.svg salida.png white 2B2B2B   # cambia un color del SVG y lo rasteriza
    python preparar_marca.py textura dibujo.jpg salida.png [--opacidad 0.16] # lineas blancas casi transparentes
    python preparar_marca.py colores logo.png                              # colores dominantes (hex)
    python preparar_marca.py transparente logo.jpg salida.png [--max 1600] # logo sobre blanco -> fondo transparente
    python preparar_marca.py oscuro logo.png salida.png --conservar F18A00 # version para fondo oscuro: acento + blanco

Tambien se pueden importar las funciones desde un preparar_recursos.py del cliente.
"""
import argparse
import os
import subprocess
from collections import Counter

from PIL import Image, ImageDraw, ImageOps

from _navegador import chrome_o_error  # noqa: E402  (Chrome en Windows, macOS o Linux)


def recortar(entrada, salida, max_lado=700, umbral_alfa=8):
    """Recorta los margenes transparentes (o blancos si no hay alfa) y limita el tamano."""
    im = Image.open(entrada).convert('RGBA')
    if im.getchannel('A').getextrema()[0] < 250:
        caja = im.getchannel('A').point(lambda a: 255 if a > umbral_alfa else 0).getbbox()
    else:
        caja = ImageOps.invert(im.convert('L')).point(lambda v: 255 if v > 12 else 0).getbbox()
    if caja:
        im = im.crop(caja)
    im.thumbnail((max_lado, max_lado), Image.LANCZOS)
    im.save(salida, optimize=True)
    return im.size


def circulo(entrada, salida, max_lado=900):
    """Logo circular sobre fondo blanco -> circulo con fondo transparente (Cliente B)."""
    im = Image.open(entrada).convert('RGBA')
    w, h = im.size
    fila = [im.getpixel((x, h // 2))[:3] for x in range(w // 3)]
    borde = next((x for x, p in enumerate(fila) if sum(p) < 700), 0)
    mascara = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mascara).ellipse((borde - 2, borde - 2, w - borde + 2, h - borde + 2), fill=255)
    im.putalpha(mascara)
    im = im.crop((max(0, borde - 3), max(0, borde - 3), min(w, w - borde + 3), min(h, h - borde + 3)))
    im.thumbnail((max_lado, max_lado), Image.LANCZOS)
    im.save(salida, optimize=True)
    return im.size


def svg_a_png(svg_texto, salida, ancho=1200, alto=None):
    """Rasteriza el texto de un SVG con Chrome headless, fondo transparente."""
    import re
    if alto is None:
        m = re.search(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', svg_texto)
        alto = int(round(ancho * float(m.group(2)) / float(m.group(1)))) if m else ancho
    tmp_svg, tmp_html = salida + '.tmp.svg', salida + '.tmp.html'
    open(tmp_svg, 'w', encoding='utf-8').write(svg_texto)
    open(tmp_html, 'w', encoding='utf-8').write(
        '<html><body style="margin:0;background:transparent"><img src="file:///%s" style="width:%dpx;height:%dpx;'
        'display:block"></body></html>' % (os.path.abspath(tmp_svg).replace('\\', '/'), ancho, alto))
    subprocess.run([chrome_o_error(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--default-background-color=00000000', '--window-size=%d,%d' % (ancho, alto),
                    '--screenshot=%s' % os.path.abspath(salida), tmp_html],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    os.remove(tmp_svg)
    os.remove(tmp_html)


def svg_color(entrada, salida, color_viejo, color_nuevo, ancho=1200):
    """Version oscura de un logo blanco: cambia fill="white"/#fff por otro color (Cliente I)."""
    t = open(entrada, encoding='utf-8').read()
    nuevo = '#' + color_nuevo.lstrip('#')
    for v in {color_viejo, color_viejo.lower(), color_viejo.upper()}:
        t = t.replace('fill="%s"' % v, 'fill="%s"' % nuevo).replace('fill:%s' % v, 'fill:%s' % nuevo)
    svg_a_png(t, salida, ancho)
    return recortar(salida, salida, ancho)


def textura(entrada, salida, opacidad=0.16, umbral=40):
    """Dibujo tecnico negro sobre blanco -> lineas blancas semitransparentes para fondos oscuros."""
    gris = Image.open(entrada).convert('L')
    alfa = ImageOps.invert(gris).point(lambda v: 0 if v < umbral else min(255, int(v * opacidad)))
    out = Image.new('RGBA', gris.size, (255, 255, 255, 0))
    out.putalpha(alfa)
    out.save(salida, optimize=True)
    return out.size


def colores(entrada, n=8):
    im = Image.open(entrada).convert('RGBA')
    im.thumbnail((300, 300))
    c = Counter('#%02X%02X%02X' % p[:3] for p in im.getdata() if p[3] > 200 and not (min(p[:3]) > 235))
    return c.most_common(n)


def transparente(entrada, salida, max_lado=1600):
    """Logo en JPG/PNG sobre fondo blanco -> PNG sin fondo, con bordes suaves (Cliente H, oct/2026).

    Hace "color a alfa" con el blanco: cada pixel queda con la opacidad justa para que, puesto sobre blanco,
    se vea igual que el original. Un umbral de "casi blanco" dejaria halos dentados alrededor de las letras."""
    import numpy as np
    rgb = np.asarray(Image.open(entrada).convert('RGB')).astype(np.float64)
    a = (255.0 - rgb).max(axis=2) / 255.0
    with np.errstate(divide='ignore', invalid='ignore'):
        col = 255.0 - (255.0 - rgb) / a[..., None]
    col = np.nan_to_num(np.clip(col, 0, 255))
    im = Image.fromarray(np.dstack([col, a * 255.0]).astype(np.uint8), 'RGBA')
    caja = im.getchannel('A').point(lambda v: 255 if v > 10 else 0).getbbox()
    if caja:
        im = im.crop(caja)
    im.thumbnail((max_lado, max_lado), Image.LANCZOS)
    im.save(salida, optimize=True)
    return im.size


def oscuro(entrada, salida, conservar, tolerancia=35):
    """Version del logo para fondo oscuro: conserva el color de acento y pasa a blanco lo demas (Cliente H: simbolo
    naranja, letras pizarra -> blancas). La entrada debe venir con fondo transparente (usa `transparente` antes).

    Separa por tono (hue) y no por saturacion: tras quitar el fondo, un gris oscuro puede quedar muy saturado.
    El alfa de lo que pasa a blanco se estira, porque un gris sobre blanco nunca llega a opacidad plena y
    el blanco se veria gris claro."""
    import numpy as np
    arr = np.asarray(Image.open(entrada).convert('RGBA')).astype(np.float64)
    r, g, b = arr[..., 0] / 255, arr[..., 1] / 255, arr[..., 2] / 255
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    d = mx - mn
    with np.errstate(divide='ignore', invalid='ignore'):
        h = np.where(d == 0, 0, np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4))) * 60
        s = np.where(mx == 0, 0, d / mx)
    c = conservar.lstrip('#')
    cr, cg, cb = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    cmx, cmn = max(cr, cg, cb), min(cr, cg, cb)
    cd = cmx - cmn
    if cd == 0:
        hc = 0
    elif cmx == cr:
        hc = ((cg - cb) / cd % 6) * 60
    elif cmx == cg:
        hc = ((cb - cr) / cd + 2) * 60
    else:
        hc = ((cr - cg) / cd + 4) * 60
    dist = np.abs((h - hc + 180) % 360 - 180)
    acento = (dist < tolerancia) & (s > 0.35)
    resto = ~acento & (arr[..., 3] > 10)
    arr[~acento, 0:3] = 255.0
    if resto.any():
        tope = np.percentile(arr[resto, 3], 95)
        arr[~acento, 3] = np.clip(arr[~acento, 3] * 255.0 / max(tope, 1), 0, 255)
    im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    im.save(salida, optimize=True)
    return im.size


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('recortar'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--max', type=int, default=700)
    p = sub.add_parser('circulo'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--max', type=int, default=900)
    p = sub.add_parser('svg_color'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('viejo'); p.add_argument('nuevo')
    p = sub.add_parser('textura'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--opacidad', type=float, default=0.16)
    p = sub.add_parser('colores'); p.add_argument('entrada')
    p = sub.add_parser('transparente'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--max', type=int, default=1600)
    p = sub.add_parser('oscuro'); p.add_argument('entrada'); p.add_argument('salida'); p.add_argument('--conservar', required=True)
    p.add_argument('--tolerancia', type=float, default=35)
    a = ap.parse_args()
    if a.cmd == 'recortar':
        print(recortar(a.entrada, a.salida, a.max))
    elif a.cmd == 'circulo':
        print(circulo(a.entrada, a.salida, a.max))
    elif a.cmd == 'svg_color':
        print(svg_color(a.entrada, a.salida, a.viejo, a.nuevo))
    elif a.cmd == 'textura':
        print(textura(a.entrada, a.salida, a.opacidad))
    elif a.cmd == 'transparente':
        print(transparente(a.entrada, a.salida, a.max))
    elif a.cmd == 'oscuro':
        print(oscuro(a.entrada, a.salida, a.conservar, a.tolerancia))
    else:
        for c, n in colores(a.entrada):
            print(c, n)
