# -*- coding: utf-8 -*-
"""Presentación genérica en PPTX desde una especificación (schemas/presentacion.schema.json).

    python presentaciones/scripts/presentacion.py presentaciones/ejemplos/aurora_ejecutiva.json --png

Cada diapositiva usa una composición del catálogo (presentaciones/composiciones.md): portada, seccion,
cifras, grafica, dos_graficas, grafica_cifras, hallazgos y cierre. Los datos salen de un dataset
normalizado y la marca de un perfil de tokens, así que sirve para cualquier origen (TalentLMS, CSV, Excel...).

Para los reportes mensuales de clientes con tema propio sigue usándose motor/scripts/reporte.py: este
generador es la vía genérica, sin plantilla de Excel ni reglas de S7.
"""
import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
for sub in ('nucleo/scripts', 'graficas/scripts', 'datos/scripts', 'revision/scripts', 'motor/scripts'):
    sys.path.insert(0, os.path.join(SKILL, *sub.split('/')))

import componer as C  # noqa: E402
import esquemas  # noqa: E402
from graficas import _rect, mezclar, sobre  # noqa: E402
from marca import cargar, graficas_de  # noqa: E402

W, H = C.LIENZO_W, C.LIENZO_H


def _ruta_rel(base, ruta):
    return ruta if os.path.isabs(ruta) else os.path.normpath(os.path.join(os.path.dirname(base), ruta))


def _lectura(g, sl, perfil, x, y, w, h, texto):
    """Panel de lectura: filete de acento a la izquierda y 2–3 líneas en tinta secundaria."""
    _rect(sl.shapes, x, y, 0.04, min(h, 1.1), g.p['primario'])
    g._texto(sl.shapes, x + 0.18, y, w - 0.18, h, texto, perfil['tipografia']['escala']['texto'], g.p['tinta2'], ajustar=True, anchor='t')


def portada(g, sl, perfil, ds, d, spec):
    p = g.p
    _rect(sl.shapes, 0, 0, 0.32, H, p['primario'])                     # banda de marca a sangre
    _rect(sl.shapes, 0.32, 0, 0.06, H, mezclar(p['primario'], p['fondo'], 0.55))
    t = perfil['tipografia']
    g._texto(sl.shapes, 1.0, 1.7, 7.8, 1.2, d.get('titulo') or spec['titulo'], t['escala']['portada'], p['tinta'], cifra=True,
             ajustar=True, anchor='b', fuente=t.get('titulos'))
    if d.get('subtitulo'):
        g._texto(sl.shapes, 1.0, 3.0, 7.8, 0.4, d['subtitulo'], t['escala']['subtitulo'], p['tinta2'], anchor='t')
    g._texto(sl.shapes, 1.0, 3.45, 7.8, 0.3, ds['periodo']['etiqueta'], t['escala']['texto'], p['tinta3'], anchor='t')
    logo = perfil['logo'].get('archivo')
    if logo:
        sl.shapes.add_picture(os.path.join(os.path.dirname(perfil['_ruta']), logo), *_pulgadas(8.3, 0.45, 1.25))


def _pulgadas(x, y, w):
    from pptx.util import Inches
    return Inches(x), Inches(y), Inches(w)


def seccion(g, sl, perfil, ds, d, spec):
    p = g.p
    _rect(sl.shapes, 0, 0, W, H, p['primario'])
    t = perfil['tipografia']
    g._texto(sl.shapes, perfil['espaciado']['margen'], 2.1, 8.5, 1.0, d.get('titulo', ''), t['escala']['portada'] - 4,
             sobre(p['primario'], p), cifra=True, ajustar=True, anchor='m', fuente=t.get('titulos'))


def _cuerpo(perfil, d):
    e = perfil['espaciado']
    return e['margen'], e['margen_superior'] + (0.85 if d.get('subtitulo') else 0.68), e['pie_y'] - 0.18


def cifras(g, sl, perfil, ds, d, spec):
    m, y0, y1 = _cuerpo(perfil, d)
    ks = d.get('kpis') or [k['id'] for k in ds['kpis'][:4]]
    C.fila_cifras(g, sl, m, y0 + 0.55, W - 2 * m, 1.5, ds, perfil, ks, size_max=44)
    if d.get('lectura'):                                # la lectura de esta composición se lee como una frase destacada
        e = perfil['tipografia']['escala']
        _rect(sl.shapes, m, y0 + 2.5, 0.04, 0.62, g.p['primario'])
        g._texto(sl.shapes, m + 0.22, y0 + 2.45, (W - 2 * m) * 0.8, y1 - y0 - 2.45, d['lectura'], e['subtitulo'] + 1, g.p['tinta'],
                 ajustar=True, anchor='t')


def grafica(g, sl, perfil, ds, d, spec):
    m, y0, y1 = _cuerpo(perfil, d)
    pnl = d['panel']
    s = C.serie(ds, pnl['serie'])
    ancho = (W - 2 * m) * (0.66 if d.get('lectura') else 1.0)
    C.rotulo(g, sl, perfil, m, y0, ancho, pnl.get('titulo') or s['nombre'])
    C.dibujar_serie(g, sl, m, y0 + 0.36, ancho, y1 - y0 - 0.36, ds, perfil, s,
                    None if pnl.get('grafica') in (None, 'auto') else pnl['grafica'], pnl.get('opciones'))
    if d.get('lectura'):
        _lectura(g, sl, perfil, m + ancho + 0.45, y0 + 0.36, W - 2 * m - ancho - 0.45, y1 - y0 - 0.36, d['lectura'])


def dos_graficas(g, sl, perfil, ds, d, spec):
    m, y0, y1 = _cuerpo(perfil, d)
    med = perfil['espaciado']['medianil'] + 0.25
    ancho = (W - 2 * m - med) / 2
    for i, pnl in enumerate(d['paneles']):
        s = C.serie(ds, pnl['serie'])
        x = m + i * (ancho + med)
        C.rotulo(g, sl, perfil, x, y0, ancho, pnl.get('titulo') or s['nombre'])
        C.dibujar_serie(g, sl, x, y0 + 0.36, ancho, y1 - y0 - 0.36, ds, perfil, s,
                        None if pnl.get('grafica') in (None, 'auto') else pnl['grafica'], pnl.get('opciones'))


def grafica_cifras(g, sl, perfil, ds, d, spec):
    m, y0, y1 = _cuerpo(perfil, d)
    pnl = d['panel']
    s = C.serie(ds, pnl['serie'])
    ancho = (W - 2 * m) * 0.64
    C.rotulo(g, sl, perfil, m, y0, ancho, pnl.get('titulo') or s['nombre'])
    C.dibujar_serie(g, sl, m, y0 + 0.36, ancho, y1 - y0 - 0.36, ds, perfil, s,
                    None if pnl.get('grafica') in (None, 'auto') else pnl['grafica'], pnl.get('opciones'))
    ks = d.get('kpis') or []
    xk = m + ancho + 0.5
    alto = (y1 - y0 - 0.2) / max(1, len(ks))
    for i, kid in enumerate(ks):
        C.fila_cifras(g, sl, xk, y0 + 0.2 + i * alto, W - m - xk, min(1.15, alto - 0.1), ds, perfil, [kid])


def hallazgos(g, sl, perfil, ds, d, spec):
    """Hasta 3 ítems en columnas: cifra (opcional), título y texto. Sin tarjetas con sombra: aire y filete."""
    m, y0, y1 = _cuerpo(perfil, d)
    items = d.get('items') or []
    n = max(1, len(items))
    med = 0.45
    ancho = (W - 2 * m - med * (n - 1)) / n
    t = perfil['tipografia']
    for i, it in enumerate(items):
        x = m + i * (ancho + med)
        y = y0 + 0.25
        _rect(sl.shapes, x, y, ancho, 0.035, g.p['primario'])
        y += 0.2
        if it.get('cifra'):
            g._texto(sl.shapes, x, y, ancho, 0.62, it['cifra'], t['escala']['cifra'], g.p['tinta'], cifra=True, anchor='t')
            y += 0.62
            if it.get('rotulo_cifra'):
                g._texto(sl.shapes, x, y, ancho, 0.22, it['rotulo_cifra'], t['escala']['rotulo'], g.p['tinta3'], anchor='t')
                y += 0.3
        g._texto(sl.shapes, x, y, ancho, 0.5, it['titulo'], t['escala']['subtitulo'], g.p['tinta'], cifra=True, ajustar=True, anchor='t')
        y += 0.56
        if it.get('texto'):
            g._texto(sl.shapes, x, y, ancho, y1 - y, it['texto'], t['escala']['texto'], g.p['tinta2'], ajustar=True, anchor='t')


def cierre(g, sl, perfil, ds, d, spec):
    p = g.p
    _rect(sl.shapes, 0, 0, W, H, p['primario'])
    tinta = sobre(p['primario'], p)
    t = perfil['tipografia']
    m = perfil['espaciado']['margen']
    g._texto(sl.shapes, m, 0.8, W - 2 * m, 0.6, d.get('titulo') or 'Próximos pasos', t['escala']['titulo'] + 4, tinta, cifra=True,
             anchor='t', fuente=t.get('titulos'))
    y = 1.75
    for i, it in enumerate(d.get('items') or [], start=1):
        g._texto(sl.shapes, m, y, 0.5, 0.4, '%d' % i, t['escala']['titulo'], tinta, cifra=True, anchor='t')
        g._texto(sl.shapes, m + 0.6, y + 0.02, W - 2 * m - 0.6, 0.32, it['titulo'], t['escala']['subtitulo'], tinta, cifra=True, anchor='t')
        if it.get('texto'):
            g._texto(sl.shapes, m + 0.6, y + 0.36, W - 2 * m - 0.6, 0.5, it['texto'], t['escala']['texto'], tinta, ajustar=True, anchor='t')
        y += 1.05


COMPOSICIONES = {'portada': portada, 'seccion': seccion, 'cifras': cifras, 'grafica': grafica, 'dos_graficas': dos_graficas,
                 'grafica_cifras': grafica_cifras, 'hallazgos': hallazgos, 'cierre': cierre}
SIN_ENCABEZADO = {'portada', 'seccion', 'cierre'}


def revisar_spec(spec):
    """Reglas de contenido que el esquema no expresa. Devuelve avisos; los errores detienen."""
    avisos = []
    seguidas = 1
    comps = [d['composicion'] for d in spec['diapositivas']]
    for i in range(1, len(comps)):
        seguidas = seguidas + 1 if comps[i] == comps[i - 1] else 1
        if seguidas == 3:
            avisos.append('Tres diapositivas seguidas con la composición "%s" (desde la %d): alterna para no repetir la misma estructura.'
                          % (comps[i], i - 1))
    for i, d in enumerate(spec['diapositivas'], start=1):
        c = d['composicion']
        if c in ('grafica', 'grafica_cifras') and not d.get('panel'):
            raise SystemExit('Diapositiva %d (%s): falta "panel".' % (i, c))
        if c == 'dos_graficas' and len(d.get('paneles') or []) != 2:
            raise SystemExit('Diapositiva %d (dos_graficas): lleva exactamente 2 paneles.' % i)
        if c not in SIN_ENCABEZADO and not d.get('titulo'):
            raise SystemExit('Diapositiva %d (%s): falta el título; en un reporte el título dice la conclusión.' % (i, c))
        if d.get('lectura') and len(d['lectura'].split()) > 40:
            avisos.append('Diapositiva %d: la lectura tiene %d palabras; los reportes llevan 2–3 líneas (≈30).' % (i, len(d['lectura'].split())))
    return avisos


def construir(ruta_spec, salida=None):
    from pptx import Presentation
    from pptx.util import Inches
    with open(ruta_spec, encoding='utf-8') as f:
        spec = json.load(f)
    errores, _ = esquemas.validar(spec, 'presentacion')
    if errores:
        raise SystemExit('La especificación no cumple schemas/presentacion.schema.json:\n  ' + '\n  '.join(errores))
    avisos = revisar_spec(spec)
    ref = spec['perfil']
    perfil = cargar(_ruta_rel(ruta_spec, ref) if ref.endswith('.json') else ref)
    with open(_ruta_rel(ruta_spec, spec['datos']), encoding='utf-8') as f:
        ds = json.load(f)
    from validar_datos import revisar
    err, av_datos = revisar(ds)
    if err:
        raise SystemExit('El dataset tiene errores:\n  ' + '\n  '.join(err))
    g = graficas_de(perfil)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    for n, d in enumerate(spec['diapositivas'], start=1):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        C.fondo(sl, perfil)
        c = d['composicion']
        if c not in SIN_ENCABEZADO:
            C.encabezado(g, sl, perfil, d['titulo'], d.get('subtitulo'))
        COMPOSICIONES[c](g, sl, perfil, ds, d, spec)
        if c not in SIN_ENCABEZADO:
            C.pie(g, sl, perfil, '%s · %s' % (spec['titulo'], C.texto_fuente(ds, g.idioma)), n)
    carpeta = salida or os.path.join(os.path.dirname(os.path.abspath(ruta_spec)), 'salida')
    os.makedirs(carpeta, exist_ok=True)
    out = os.path.join(carpeta, os.path.splitext(os.path.basename(ruta_spec))[0] + '.pptx')
    prs.save(out)
    return out, avisos + ['dato: ' + a for a in av_datos], perfil


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Presentación genérica en PPTX')
    ap.add_argument('spec')
    ap.add_argument('--salida')
    ap.add_argument('--png', action='store_true')
    a = ap.parse_args()
    out, avisos, perfil = construir(a.spec, a.salida)
    print('Presentación:', out)
    for x in avisos:
        print('  !', x)
    from lint_pptx import revisar
    r = revisar(out, perfil)
    print('  revisión automática: %d errores, %d avisos' % (r['errores'], r['avisos']))
    for h in r['hallazgos']:
        print('   ', h['severidad'], 'D%02d' % h['diapositiva'], h['tipo'], h['mensaje'][:100])
    if a.png:
        from rm.render import exportar_png, hoja_contactos
        carpeta = os.path.join(os.path.dirname(out), os.path.splitext(os.path.basename(out))[0] + '_png')
        pngs = exportar_png(out, carpeta)
        print('  hoja:', hoja_contactos(pngs, os.path.join(carpeta, 'hoja_de_contactos.png')))


if __name__ == '__main__':
    main()
