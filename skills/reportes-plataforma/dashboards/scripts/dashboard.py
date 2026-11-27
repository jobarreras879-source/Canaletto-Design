# -*- coding: utf-8 -*-
"""Dashboard estático en PPTX desde una especificación (schemas/dashboard.schema.json).

    python dashboards/scripts/dashboard.py dashboards/ejemplos/aurora_comercial.json --png
    python dashboards/scripts/dashboard.py <spec.json> --salida <carpeta>

Una diapositiva 16:9 por cada 3 paneles: encabezado, fila de KPI y los paneles en columnas. Cada gráfica es
nativa y editable (kit de graficas/). Límites por audiencia (guia.md): un dashboard que no cabe se parte
en varias diapositivas o se recorta en la especificación; nunca se encoge la letra para que quepa.
Solo dashboards estáticos: un PPTX no filtra, no tiene tooltips ni se actualiza solo.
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
from marca import cargar, graficas_de  # noqa: E402

LIMITES = {'ejecutivo': (4, 3), 'operativo': (5, 3), 'analitico': (4, 3)}     # (KPI, paneles por diapositiva)


def _cargar_spec(ruta):
    with open(ruta, encoding='utf-8') as f:
        spec = json.load(f)
    errores, _ = esquemas.validar(spec, 'dashboard')
    if errores:
        raise SystemExit('La especificación no cumple schemas/dashboard.schema.json:\n  ' + '\n  '.join(errores))
    if spec.get('tipo') == 'interactivo':
        raise SystemExit('Un dashboard interactivo no se puede hacer en PPTX (no filtra ni tiene tooltips). '
                         'Para uno interactivo usa una página HTML con la skill dataviz; para PPTX, tipo "estatico".')
    return spec


def _ruta_rel(base, ruta):
    return ruta if os.path.isabs(ruta) else os.path.normpath(os.path.join(os.path.dirname(base), ruta))


def construir(ruta_spec, salida=None):
    from pptx import Presentation
    from pptx.util import Inches
    spec = _cargar_spec(ruta_spec)
    perfil_ref = spec['perfil']
    perfil = cargar(_ruta_rel(ruta_spec, perfil_ref) if perfil_ref.endswith('.json') else perfil_ref)
    with open(_ruta_rel(ruta_spec, spec['datos']), encoding='utf-8') as f:
        ds = json.load(f)
    from validar_datos import revisar
    err, avisos = revisar(ds)
    if err:
        raise SystemExit('El dataset tiene errores:\n  ' + '\n  '.join(err))
    aud = spec.get('audiencia', 'ejecutivo')
    max_k, max_p = LIMITES[aud]
    if len(spec['kpis']) > max_k:
        raise SystemExit('Un dashboard %s lleva hasta %d KPI y la especificación pide %d. Deja los que cambian una '
                         'decisión y pasa el resto a un panel o a otra diapositiva.' % (aud, max_k, len(spec['kpis'])))
    g = graficas_de(perfil)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(C.LIENZO_W), Inches(C.LIENZO_H)
    e = perfil['espaciado']
    m, med = e['margen'], e['medianil'] + 0.15
    tendencias = {k: [p.get('y') for p in C.serie(ds, sid)['puntos']][-6:] for k, sid in (spec.get('tendencias') or {}).items()}
    paneles = spec['paneles']
    grupos = []                                          # paneles por diapositiva según su ancho (3 columnas)
    actual, cols = [], 0
    for pnl in paneles:
        a = pnl.get('ancho', 1)
        if cols + a > 3 or len(actual) >= max_p:
            grupos.append(actual)
            actual, cols = [], 0
        actual.append(pnl)
        cols += a
    if actual:
        grupos.append(actual)
    usadas = []
    for n, grupo in enumerate(grupos, start=1):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        C.fondo(sl, perfil)
        titulo = spec['titulo'] + (' (continuación)' if n > 1 else '')
        derecha = ds['periodo']['etiqueta'] + ((' · vs ' + ds['periodo']['anterior']) if ds['periodo'].get('anterior') else '')
        C.encabezado(g, sl, perfil, titulo, spec.get('subtitulo'), derecha=derecha)
        y_kpi = e['margen_superior'] + (0.82 if spec.get('subtitulo') else 0.6)
        alto_kpi = 1.0
        if n == 1 and spec['kpis']:
            avisos = avisos + C.fila_cifras(g, sl, m, y_kpi, C.LIENZO_W - 2 * m, alto_kpi, ds, perfil, spec['kpis'], tendencias)
            y_pan = y_kpi + alto_kpi + 0.3
        else:
            y_pan = y_kpi + 0.1
        alto_pan = e['pie_y'] - 0.2 - y_pan
        total_cols = sum(p.get('ancho', 1) for p in grupo)
        unidad = (C.LIENZO_W - 2 * m - med * (len(grupo) - 1)) / total_cols
        x = m
        for pnl in grupo:
            w = unidad * pnl.get('ancho', 1)
            if pnl.get('kpi'):
                k = C.kpi(ds, pnl['kpi'])
                C.rotulo(g, sl, perfil, x, y_pan, w, pnl.get('titulo') or k['nombre'])
                funcion = pnl.get('grafica') or 'anillo'
                d = min(w * 0.7, alto_pan - 0.5)
                if k.get('valor') is None:
                    g._vacio(sl.shapes, x, y_pan + 0.35, w, alto_pan - 0.35, 'Sin dato en el periodo')
                elif funcion == 'medidor':
                    g.medidor(sl, x + (w - d) / 2, y_pan + 0.4, d, k['valor'], etiqueta=pnl.get('opciones', {}).get('etiqueta'))
                else:
                    g.anillo(sl, x + (w - d) / 2, y_pan + 0.4, d, k['valor'], etiqueta=pnl.get('opciones', {}).get('etiqueta'))
                usadas.append(funcion)
            else:
                s = C.serie(ds, pnl['serie'])
                C.rotulo(g, sl, perfil, x, y_pan, w, pnl.get('titulo') or s['nombre'])
                funcion = None if pnl.get('grafica') in (None, 'auto') else pnl['grafica']
                usadas.append(C.dibujar_serie(g, sl, x, y_pan + 0.34, w, alto_pan - 0.34, ds, perfil, s, funcion, pnl.get('opciones')))
            x += w + med
        C.pie(g, sl, perfil, C.texto_fuente(ds, g.idioma) + ((' · ' + spec['nota']) if spec.get('nota') else ''), n if len(grupos) > 1 else None)
    carpeta = salida or os.path.join(os.path.dirname(os.path.abspath(ruta_spec)), 'salida')
    os.makedirs(carpeta, exist_ok=True)
    out = os.path.join(carpeta, os.path.splitext(os.path.basename(ruta_spec))[0] + '.pptx')
    prs.save(out)
    return out, usadas, avisos


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Dashboard estático en PPTX')
    ap.add_argument('spec')
    ap.add_argument('--salida')
    ap.add_argument('--png', action='store_true', help='exportar a PNG (PowerPoint o LibreOffice)')
    a = ap.parse_args()
    out, usadas, avisos = construir(a.spec, a.salida)
    print('Dashboard:', out)
    print('  gráficas:', ', '.join(usadas))
    for x in avisos:
        print('  !', x)
    from lint_pptx import revisar
    r = revisar(out)
    print('  revisión automática: %d errores, %d avisos' % (r['errores'], r['avisos']))
    for h in r['hallazgos']:
        print('   ', h['severidad'], 'D%02d' % h['diapositiva'], h['tipo'], h['mensaje'][:90])
    if a.png:
        from rm.render import exportar_png
        carpeta = os.path.join(os.path.dirname(out), os.path.splitext(os.path.basename(out))[0] + '_png')
        print('  PNG:', ', '.join(os.path.basename(p) for p in exportar_png(out, carpeta)))


if __name__ == '__main__':
    main()
