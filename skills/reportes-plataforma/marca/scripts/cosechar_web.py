# -*- coding: utf-8 -*-
"""Saca de la web de un cliente todo lo necesario para disenar su deck.

    python cosechar_web.py https://cliente-i.com/ --destino <proyecto>\\Cliente I\\recursos_marca
    python cosechar_web.py https://www.talentlms.com/learning-playground https://www.talentlms.com/mobile \\
        --destino <proyecto>\\Cliente E\\recursos_talentlms --sin-rastreo

Que hace:
  1. Descarga la pagina (y, salvo --sin-rastreo, las paginas internas enlazadas desde ella, hasta --max).
  2. Junta todas las imagenes: <img>, srcset, url() del CSS en linea y de las hojas de estilo del mismo dominio.
     Quita las copias redimensionadas de WordPress (-300x200) y lo que parezca menu, avatar o logo de terceros.
  3. Descarga todo a <destino>/web, pasa los .webp a .png y los .svg a PNG transparente con Chrome headless
     (<destino>/svg_png). Los SVG suelen ser los dibujos de marca (los patos de Cliente I).
  4. Captura la portada de la web en tiramos (<destino>/captura_1.png...) para ver la linea grafica.
  5. Cuenta los colores hex y las fuentes del HTML/CSS (colores_y_fuentes.txt).
  6. Arma <destino>/hoja_imagenes.png sobre gris medio para elegir que usar.
"""
import argparse
import os
import re
import subprocess
from collections import Counter
from urllib.parse import urljoin, urlparse

from PIL import Image, ImageDraw

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36'
from _navegador import chrome_o_error  # noqa: E402  (Chrome en Windows, macOS o Linux)
EXT = r'\.(?:png|jpe?g|svg|webp|gif)'
EXCLUIR_DEF = (r'menu|nav-bar|podcast|apple-touch|avatar|gravatar|award|g2-|capterra|flag|webinar|ebook|'
               r'author|visualwebsiteoptimizer|pixel|spacer|emoji')


def curl(url, destino, timeout=120):
    r = subprocess.run(['curl', '-sL', '-A', UA, '-o', destino, '-w', '%{http_code}', url],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip()


def leer(ruta):
    return open(ruta, encoding='utf-8', errors='ignore').read()


def imagenes_de(texto, base):
    urls = set()
    for m in re.findall(r'(?:src|href|data-src|data-lazy-src)=["\']([^"\']+' + EXT + r')(?:\?[^"\']*)?["\']', texto, re.I):
        urls.add(urljoin(base, m))
    for grupo in re.findall(r'srcset=["\']([^"\']+)["\']', texto, re.I):
        for parte in grupo.split(','):
            u = parte.strip().split(' ')[0]
            if re.search(EXT + '$', u, re.I):
                urls.add(urljoin(base, u))
    for m in re.findall(r'url\(\s*["\']?([^"\')]+' + EXT + r')', texto, re.I):
        urls.add(urljoin(base, m))
    for m in re.findall(r'(https?://[^"\'\s)]+' + EXT + ')', texto, re.I):
        urls.add(m)
    return urls


def rasterizar_svg(svg, png, ancho=900):
    txt = leer(svg)[:4000]
    m = re.search(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', txt)
    w, h = (float(m.group(1)), float(m.group(2))) if m else (1, 1)
    alto = max(1, int(round(ancho * h / w)))
    html = png[:-4] + '_tmp.html'
    open(html, 'w', encoding='utf-8').write(
        '<html><body style="margin:0;background:transparent"><img src="file:///%s" style="width:%dpx;height:%dpx;'
        'display:block"></body></html>' % (svg.replace('\\', '/'), ancho, alto))
    subprocess.run([chrome_o_error(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--default-background-color=00000000', '--window-size=%d,%d' % (ancho, alto),
                    '--screenshot=%s' % png, html], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    os.remove(html)


def hoja(rutas, salida, celda=220, cols=7, fondo=(120, 120, 120)):
    filas = max(1, (len(rutas) + cols - 1) // cols)
    h = Image.new('RGB', (cols * celda, filas * (celda + 26)), fondo)
    d = ImageDraw.Draw(h)
    for k, ruta in enumerate(rutas):
        try:
            im = Image.open(ruta).convert('RGBA')
        except Exception:
            continue
        im.thumbnail((celda - 12, celda - 12))
        x, y = (k % cols) * celda, (k // cols) * (celda + 26)
        h.paste(im, (x + (celda - im.width) // 2, y + (celda - im.height) // 2), im)
        d.text((x + 4, y + celda + 4), os.path.basename(ruta)[:34], fill=(255, 255, 255))
    h.save(salida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('urls', nargs='+')
    ap.add_argument('--destino', required=True)
    ap.add_argument('--sin-rastreo', action='store_true', help='solo las URL dadas, sin seguir enlaces internos')
    ap.add_argument('--max', type=int, default=15, help='maximo de paginas internas a rastrear')
    ap.add_argument('--excluir', default=EXCLUIR_DEF, help='regex de nombres de imagen a descartar')
    a = ap.parse_args()

    dest = a.destino
    pag_dir, web_dir, svg_dir = (os.path.join(dest, x) for x in ('paginas', 'web', 'svg_png'))
    for d in (pag_dir, web_dir, svg_dir):
        os.makedirs(d, exist_ok=True)

    dominio = urlparse(a.urls[0]).netloc.replace('www.', '')
    cola, vistas = list(a.urls), []
    while cola and len(vistas) < len(a.urls) + (0 if a.sin_rastreo else a.max):
        url = cola.pop(0)
        if url in vistas:
            continue
        nombre = re.sub(r'[^a-z0-9]+', '_', urlparse(url).path.lower()).strip('_') or 'inicio'
        ruta = os.path.join(pag_dir, nombre + '.html')
        codigo = curl(url, ruta)
        vistas.append(url)
        print('pagina', codigo, url)
        if a.sin_rastreo or codigo != '200':
            continue
        for h in re.findall(r'href=["\'](https?://[^"\'#?]+|/[^"\'#?]*)["\']', leer(ruta)):
            u = urljoin(url, h)
            p = urlparse(u)
            if p.netloc.replace('www.', '') == dominio and not re.search(
                    r'\.(css|js|xml|json|png|jpe?g|svg|webp|pdf|ico)$|/(wp-json|feed|comments|cart|my-account)', p.path):
                if u.rstrip('/') not in [v.rstrip('/') for v in vistas + cola]:
                    cola.append(u)

    # hojas de estilo del mismo dominio
    textos = []
    for f in os.listdir(pag_dir):
        if f.endswith('.html'):
            t = leer(os.path.join(pag_dir, f))
            textos.append((t, a.urls[0]))
            for css in re.findall(r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\']', t, re.I):
                u = urljoin(a.urls[0], css)
                if urlparse(u).netloc.replace('www.', '') == dominio:
                    nombre_css = os.path.join(pag_dir, re.sub(r'[^a-z0-9]+', '_', urlparse(u).path.lower()) + '.css')
                    if not os.path.exists(nombre_css):
                        curl(u, nombre_css)
                    textos.append((leer(nombre_css), u))

    excluir = re.compile(a.excluir, re.I)
    urls = set()
    for t, base in textos:
        for u in imagenes_de(t, base):
            u = re.sub(r'-\d+x\d+(?=' + EXT + '$)', '', u.split('?')[0])
            if not excluir.search(u) and '/fonts/' not in u:
                urls.add(u)
    print(len(urls), 'imagenes')
    for u in sorted(urls):
        destino = os.path.join(web_dir, os.path.basename(urlparse(u).path))
        if not os.path.exists(destino):
            curl(u, destino)

    rutas = []
    for f in sorted(os.listdir(web_dir)):
        r = os.path.join(web_dir, f)
        if f.lower().endswith('.svg'):
            png = os.path.join(svg_dir, f[:-4] + '.png')
            if not os.path.exists(png):
                rasterizar_svg(r, png)
            rutas.append(png)
            continue
        try:
            im = Image.open(r)
            im.load()
        except Exception:
            continue
        if f.lower().endswith('.webp'):
            nuevo = r[:-5] + '.png'
            im.convert('RGBA').save(nuevo)
            os.remove(r)
            r = nuevo
        rutas.append(r)
    hoja(rutas, os.path.join(dest, 'hoja_imagenes.png'))

    # captura de la portada en tramos
    cap = os.path.join(dest, 'captura_web.png')
    subprocess.run([chrome_o_error(), '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1440,4200',
                    '--screenshot=%s' % cap, a.urls[0]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   timeout=90)
    if os.path.exists(cap):
        im = Image.open(cap)
        for i, y0 in enumerate(range(0, im.height, 1400), start=1):
            parte = im.crop((0, y0, im.width, min(y0 + 1400, im.height)))
            parte.resize((1080, int(parte.height * 1080 / im.width))).save(os.path.join(dest, 'captura_%d.png' % i))

    # colores y fuentes
    todo = '\n'.join(t for t, _ in textos)
    colores = Counter(c.upper() for c in re.findall(r'#[0-9a-fA-F]{6}\b', todo))
    fuentes = Counter(f.strip() for f in re.findall(r'font-family\s*:\s*([^;}"]+)', todo))
    gfonts = set(re.findall(r'fonts\.googleapis\.com/css2?\?family=([^"\'&]+)', todo))
    with open(os.path.join(dest, 'colores_y_fuentes.txt'), 'w', encoding='utf-8') as f:
        f.write('Colores mas usados:\n' + '\n'.join('%s  %d' % kv for kv in colores.most_common(25)))
        f.write('\n\nFuentes:\n' + '\n'.join('%s  %d' % kv for kv in fuentes.most_common(15)))
        f.write('\n\nGoogle Fonts: %s\n' % ', '.join(sorted(gfonts)))
    print('Listo:', len(rutas), 'imagenes ->', os.path.join(dest, 'hoja_imagenes.png'))


if __name__ == '__main__':
    main()
