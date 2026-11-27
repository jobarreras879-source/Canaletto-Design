# -*- coding: utf-8 -*-
"""Revisión automática de un PPTX: lo mecánico que se puede medir sin mirar la diapositiva.

    python revision/scripts/lint_pptx.py deck.pptx
    python revision/scripts/lint_pptx.py deck.pptx --perfil demo_aurora --json revision.json

Comprueba (cada hallazgo lleva diapositiva, tipo, severidad y forma):
  fuera          forma que se sale de la diapositiva (los fondos a sangre y las fotos se permiten)
  margen         contenido fuera de la banda de márgenes (0.45 in por defecto o el del perfil)
  letra          texto de menos de 7 pt (error) o de menos de 7.5 pt (aviso)
  desborde       texto que no cabe en su caja (estimado con el ancho real de la fuente)
  encimado       cajas de texto o bloques (gráficas agrupadas) que se tapan entre sí
  alineacion     bordes izquierdos casi iguales (a menos de 0.06 in): parece descuido, no intención
  color          rellenos fuera de la paleta del perfil (solo con --perfil)
  densidad       más de 90 palabras en una diapositiva (los reportes llevan poco texto)
  sospechoso     TODO, XXX, lorem, None, nan, %s, {}, BORRADOR
  vacia          diapositiva sin texto
  imagen_grafica imagen que parece una gráfica pegada (no editable)
No reemplaza la revisión visual: la composición, la jerarquía y el gusto se juzgan mirando el render.
"""
import argparse
import json
import os
import re
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))
sys.path.insert(0, os.path.join(SKILL, 'nucleo', 'scripts'))

EMU = 914400.0
SOSPECHOSO = re.compile(r'\bTODO\b|\bXXX\b|[Ll]orem|\bNone\b|\bnan\b|%s|%d|\{\}|BORRADOR|New course|New learning path')


def _cajas(shapes, tx=None):
    """Recorre las formas (también dentro de grupos) con su caja absoluta en pulgadas.
    Devuelve (forma, x, y, w, h, nivel, grupo_raiz)."""
    tx = tx or (lambda x, y, w, h: (x, y, w, h))
    for sh in shapes:
        if sh.left is None or sh.width is None:
            continue
        x, y, w, h = tx(sh.left / EMU, sh.top / EMU, sh.width / EMU, sh.height / EMU)
        rot = round(getattr(sh, 'rotation', 0) or 0) % 180
        if rot == 90:                                      # barras del kit: la caja guardada es la de antes de girar
            x, y, w, h = x + w / 2 - h / 2, y + h / 2 - w / 2, h, w
        yield sh, x, y, w, h
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            xfrm = sh._element.grpSpPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm')
            ch_off = xfrm.find('{http://schemas.openxmlformats.org/drawingml/2006/main}chOff')
            ch_ext = xfrm.find('{http://schemas.openxmlformats.org/drawingml/2006/main}chExt')
            if ch_off is not None and ch_ext is not None and int(ch_ext.get('cx')) and int(ch_ext.get('cy')):
                cx0, cy0 = int(ch_off.get('x')) / EMU, int(ch_off.get('y')) / EMU
                sx = (sh.width / EMU) / (int(ch_ext.get('cx')) / EMU)
                sy = (sh.height / EMU) / (int(ch_ext.get('cy')) / EMU)
                gx, gy = x, y

                def hijo(a, b, c, d, gx=gx, gy=gy, cx0=cx0, cy0=cy0, sx=sx, sy=sy):
                    return gx + (a - cx0) * sx, gy + (b - cy0) * sy, c * sx, d * sy
                yield from _cajas(sh.shapes, hijo)
            else:
                yield from _cajas(sh.shapes, tx)


def _tamanos(sh):
    return [r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size and r.text.strip()]


def _fuente(sh):
    for p in sh.text_frame.paragraphs:
        for r in p.runs:
            if r.font.name:
                return r.font.name
    return 'Segoe UI'


def _tinta(sh, x, y, w, h):
    """Caja del texto escrito (no de la caja de texto): el kit centra rótulos en cajas más anchas."""
    from graficas import ancho_texto
    from pptx.enum.text import PP_ALIGN
    tf = sh.text_frame
    if tf.word_wrap:
        return x, y, w, h
    tam = max(_tamanos(sh) or [11])
    ancho = max((ancho_texto(p.text, tam, _fuente(sh)) for p in tf.paragraphs if p.text.strip()), default=0)
    ancho = min(ancho, w) if ancho <= w * 1.08 + 0.05 else ancho
    al = tf.paragraphs[0].alignment
    if al == PP_ALIGN.CENTER:
        return x + (w - ancho) / 2, y, ancho, h
    if al == PP_ALIGN.RIGHT:
        return x + w - ancho, y, ancho, h
    return x, y, ancho, h


def _desborda(sh, w, h):
    """Líneas que ocupa el texto (ancho real de la fuente) contra las que caben en la caja."""
    from graficas import ancho_texto
    tf = sh.text_frame
    tam = max(_tamanos(sh) or [11])
    ml = (tf.margin_left or 0) / EMU + (tf.margin_right or 0) / EMU
    mv = (tf.margin_top or 0) / EMU + (tf.margin_bottom or 0) / EMU
    ancho = max(w - ml, 0.05)
    lineas = 0
    for p in tf.paragraphs:
        t = p.text
        if not t.strip():
            lineas += 1
            continue
        if tf.word_wrap is False:
            lineas += 1
            if ancho_texto(t, tam, _fuente(sh)) > ancho * 1.08 + 0.05:
                return 'el texto es más ancho que su caja (%.2f in de %.2f)' % (ancho_texto(t, tam, _fuente(sh)), ancho)
            continue
        actual, n = 0.0, 1
        for palabra in t.split(' '):
            a = ancho_texto(palabra + ' ', tam, _fuente(sh))
            if actual + a > ancho and actual > 0:
                n += 1
                actual = a
            else:
                actual += a
        lineas += n
    cabe = (h - mv) / (tam * 1.2 / 72.0)
    if lineas > cabe + 0.6 and lineas >= 2:
        return '%d líneas en una caja para %.1f' % (lineas, cabe)
    return None


def _colores_marca(perfil):
    from marca import paleta_de
    p = paleta_de(perfil)
    tokens = {v for v in p.values() if isinstance(v, str) and len(v) == 6}
    tokens |= set(p['serie'])
    for k in ('superficie',):
        if perfil['color'].get(k):
            tokens.add(perfil['color'][k])
    try:
        from graficas import ordinal, secuencial
        tokens |= set(ordinal(p, 5)) | set(secuencial(p, 6))
    except Exception:
        pass
    return tokens


def _lejos_de_marca(hexc, tokens):
    from graficas import oklab
    L, a, b = oklab(hexc)
    if (a * a + b * b) ** 0.5 < 0.035:          # neutros (grises, blanco, negro): siempre válidos
        return False
    for t in tokens:
        l2, a2, b2 = oklab(t)
        if ((L - l2) ** 2 + (a - a2) ** 2 + (b - b2) ** 2) ** 0.5 < 0.07:
            return False
    # mezclas del primario con el fondo (pasos que el kit calcula): mismo tono
    import math
    h = math.atan2(b, a)
    for t in tokens:
        l2, a2, b2 = oklab(t)
        if (a2 * a2 + b2 * b2) ** 0.5 > 0.035 and abs(math.atan2(b2, a2) - h) < 0.12:
            return False
    return True


def revisar(ruta, perfil=None, margen=None):
    prs = Presentation(ruta)
    W, H = prs.slide_width / EMU, prs.slide_height / EMU
    m = margen if margen is not None else (perfil['espaciado']['margen'] if perfil else 0.45)
    tokens = _colores_marca(perfil) if perfil else None
    out = []

    def h_(n, tipo, sev, msg, forma=''):
        out.append({'diapositiva': n, 'tipo': tipo, 'severidad': sev, 'mensaje': msg, 'forma': forma})
    fuera_de_marca = {}
    for n, s in enumerate(prs.slides, start=1):
        palabras, textos = 0, 0
        ids_top = {sh.shape_id for sh in s.shapes}
        top = []                                           # bloques de primer nivel para encimados
        for sh in s.shapes:
            if sh.left is None or sh.width is None:
                continue
            caja = (sh.left / EMU, sh.top / EMU, sh.width / EMU, sh.height / EMU)
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:     # caja real del grupo: la de sus piezas ya giradas
                hijos = [(x, y, w, h) for _, x, y, w, h in list(_cajas([sh]))[1:]]
                if hijos:
                    x0, y0 = min(c[0] for c in hijos), min(c[1] for c in hijos)
                    caja = (x0, y0, max(c[0] + c[2] for c in hijos) - x0, max(c[1] + c[3] for c in hijos) - y0)
            elif sh.has_text_frame and sh.text_frame.text.strip():
                caja = _tinta(sh, *caja)
            top.append((sh,) + caja)
        for sh, x, y, w, h in _cajas(s.shapes):
            a_sangre = (x <= 0.02 and w >= W - 0.05) or (y <= 0.02 and h >= H - 0.05)
            es_foto = sh.shape_type == MSO_SHAPE_TYPE.PICTURE
            es_grupo = sh.shape_type == MSO_SHAPE_TYPE.GROUP   # su caja guardada no gira las piezas: se revisan una a una
            if not a_sangre and not es_foto and not es_grupo and (x < -0.02 or y < -0.02 or x + w > W + 0.02 or y + h > H + 0.02):
                h_(n, 'fuera', 'error', 'se sale de la diapositiva (x %.2f–%.2f, y %.2f–%.2f)' % (x, x + w, y, y + h), sh.name)
            if es_foto and w > 2.0 and h > 1.4 and 'gráfica' in (sh.name or '').lower():
                h_(n, 'imagen_grafica', 'aviso', 'gráfica pegada como imagen: no se puede editar', sh.name)
            try:
                if sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and sh.fill.type == 1 and tokens is not None:
                    c = str(sh.fill.fore_color.rgb)
                    if _lejos_de_marca(c, tokens):
                        fuera_de_marca.setdefault(c, set()).add(n)
            except Exception:
                pass
            if not getattr(sh, 'has_text_frame', False) or not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if not t:
                continue
            textos += 1
            if sh.shape_id in ids_top:                         # los rótulos de una gráfica no son texto corrido
                palabras += len(t.split())
            ix, iy, iw, ih = _tinta(sh, x, y, w, h)
            if not a_sangre and iw > 0.3 and (ix < m - 0.06 or ix + iw > W - m + 0.06) and ix > 0.02:
                h_(n, 'margen', 'aviso', 'texto fuera de la banda de márgenes (%.2f–%.2f in): "%s"' % (ix, ix + iw, t[:30]), sh.name)
            tams = _tamanos(sh)
            if tams and min(tams) < 6.5:
                h_(n, 'letra', 'error', 'letra de %.1f pt: ilegible proyectada ("%s")' % (min(tams), t[:40]), sh.name)
            elif tams and min(tams) < 7.0:
                h_(n, 'letra', 'aviso', 'letra de %.1f pt ("%s")' % (min(tams), t[:40]), sh.name)
            d = _desborda(sh, w, h)
            if d:
                h_(n, 'desborde', 'error', '%s: "%s"' % (d, t[:50]), sh.name)
            if SOSPECHOSO.search(t):
                h_(n, 'sospechoso', 'error', 'texto sospechoso: "%s"' % t[:60], sh.name)
        # encimados entre bloques de primer nivel (las piezas dentro de una gráfica se enciman a propósito)
        bloques = [(sh, x, y, w, h) for sh, x, y, w, h in top
                   if not ((x <= 0.02 and w >= W - 0.05) or (y <= 0.02 and h >= H - 0.05))
                   and (sh.shape_type == MSO_SHAPE_TYPE.GROUP or (sh.has_text_frame and sh.text_frame.text.strip()))]
        for i in range(len(bloques)):
            for j in range(i + 1, len(bloques)):
                a, b = bloques[i], bloques[j]
                ix = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
                iy = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
                if ix > 0.04 and iy > 0.04:
                    menor = min(a[3] * a[4], b[3] * b[4]) or 1
                    ambos_grupos = a[0].shape_type == MSO_SHAPE_TYPE.GROUP and b[0].shape_type == MSO_SHAPE_TYPE.GROUP
                    if ambos_grupos and ix * iy / menor > 0.9:
                        continue                               # pieza compuesta a propósito (tarjeta con su minilínea)
                    if ix * iy / menor > 0.15:
                        h_(n, 'encimado', 'aviso', '"%s" y "%s" se tapan (%.0f%% de la menor)' % (a[0].name, b[0].name, 100 * ix * iy / menor),
                           a[0].name)
        izq = sorted({round(x, 3) for sh, x, y, w, h in top if getattr(sh, 'has_text_frame', False) and sh.has_text_frame
                      and sh.text_frame.text.strip() and w > 0.8})
        for k in range(1, len(izq)):
            if 0.012 < izq[k] - izq[k - 1] < 0.06:
                h_(n, 'alineacion', 'aviso', 'bordes izquierdos a %.3f y %.3f in: alinéalos o sepáralos con intención'
                   % (izq[k - 1], izq[k]))
        if palabras > 90:
            h_(n, 'densidad', 'aviso', '%d palabras: los reportes llevan poco texto (máximo ~90)' % palabras)
        if textos == 0:
            h_(n, 'vacia', 'aviso', 'diapositiva sin texto')
    for c, ds in sorted(fuera_de_marca.items()):
        h_(min(ds), 'color', 'aviso', 'relleno %s fuera de la paleta de la marca (diapositivas %s)' % (c, ', '.join(map(str, sorted(ds)))))
    agrupados, vistos = [], {}
    for x in out:                                          # más de 3 iguales en una diapositiva: una sola línea
        clave = (x['diapositiva'], x['tipo'], x['severidad'])
        vistos.setdefault(clave, []).append(x)
    for clave, lista in vistos.items():
        if len(lista) > 3:
            primero = dict(lista[0])
            primero['mensaje'] = '%d casos; el primero: %s' % (len(lista), primero['mensaje'])
            primero['casos'] = len(lista)
            agrupados.append(primero)
        else:
            agrupados += lista
    out = sorted(agrupados, key=lambda x: (x['diapositiva'], x['severidad'] != 'error', x['tipo']))
    return {'archivo': os.path.basename(ruta), 'diapositivas': len(prs.slides), 'hallazgos': out,
            'errores': sum(1 for x in out if x['severidad'] == 'error'), 'avisos': sum(1 for x in out if x['severidad'] == 'aviso')}


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Revisión automática de un PPTX')
    ap.add_argument('pptx')
    ap.add_argument('--perfil', help='perfil de marca (id o ruta) para revisar colores y márgenes')
    ap.add_argument('--margen', type=float)
    ap.add_argument('--json', help='guardar el resultado (lo usa puntuar.py)')
    a = ap.parse_args()
    perfil = None
    if a.perfil:
        from marca import cargar
        perfil = cargar(a.perfil)
    r = revisar(a.pptx, perfil, a.margen)
    print('== %s  (%d diapositivas): %d errores, %d avisos' % (r['archivo'], r['diapositivas'], r['errores'], r['avisos']))
    for x in r['hallazgos']:
        print('  %s D%02d %-11s %s' % ('✗' if x['severidad'] == 'error' else '!', x['diapositiva'], x['tipo'], x['mensaje']))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
    sys.exit(1 if r['errores'] else 0)


if __name__ == '__main__':
    main()
