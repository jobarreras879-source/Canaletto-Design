# -*- coding: utf-8 -*-
"""Selector de gráficas: propone la gráfica del kit según el objetivo y la forma de los datos.

    python graficas/scripts/selector.py comparacion --categorias 8
    python graficas/scripts/selector.py tendencia --categorias 12 --series 2
    python graficas/scripts/selector.py composicion --categorias 4 --totales 5 --porcentaje
    python graficas/scripts/selector.py --serie datos.json:finalizaciones     # rasgos leídos de un dataset normalizado

    from selector import elegir
    elegir('progreso', meta=True, categorias=5)  -> [{'funcion': 'bala', 'razon': ..., 'ejemplo': ...}, ...]

Reglas: vienen de dataviz (elegir la forma por el trabajo del dato), de catalogo.md §3 y de los votos del
usuario. Solo propone funciones que existen en graficas.py y nunca un diseño rechazado. Si nada del kit
sirve, lo dice (con el diseño planificado del catálogo, si lo hay) en lugar de forzar una gráfica.
"""
import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(os.path.dirname(AQUI), 'catalogo.json')

SINONIMOS = {
    'comparar': 'comparacion', 'comparación': 'comparacion', 'ranking': 'comparacion',
    'tiempo': 'tendencia', 'evolucion': 'tendencia', 'evolución': 'tendencia', 'tendencias': 'tendencia',
    'distribución': 'distribucion', 'correlación': 'correlacion', 'relacion': 'correlacion', 'relación': 'correlacion',
    'composición': 'composicion', 'partes': 'composicion', 'proporcion': 'composicion', 'proporción': 'composicion',
    'jerarquía': 'jerarquia', 'indicador': 'kpi', 'cifra': 'kpi', 'kpis': 'kpi', 'avance': 'progreso', 'meta': 'progreso',
    'flujos': 'flujo', 'embudo': 'flujo', 'geográfico': 'geografico', 'mapa': 'geografico', 'finanzas': 'financiero',
    'estadística': 'estadistico', 'estadistica': 'estadistico',
}


def _catalogo():
    with open(CATALOGO, encoding='utf-8') as f:
        return json.load(f)


def _candidatos(obj, r):
    """Lista ordenada de (funcion, razon, opciones) según el objetivo y los rasgos r."""
    n = r.get('categorias') or 0
    k = r.get('series') or 1
    out = []
    if obj == 'comparacion':
        if r.get('negativos'):
            out.append(('divergentes', 'Hay valores positivos y negativos: cada lado con su color y el signo escrito', {}))
        if r.get('dos_momentos'):
            out.append(('pesas', 'Dos momentos por fila: las pesas muestran el cambio sin apilar nada', {}))
            out.append(('pendiente', 'Dos momentos con pocas filas: la pendiente hace visible quién sube y quién baja', {}))
        if k > 1:
            if k <= 3 and n <= 6:
                out.append(('columnas', 'Hasta 3 series en pocas categorías: columnas agrupadas con leyenda', {'series': '[nombres]'}))
            out.append(('apiladas', 'Varias series que suman un total: apiladas muestran total y partes', {}))
        if n > 6 or r.get('nombres_largos'):
            out.append(('barras', 'Ranking o nombres largos: barras horizontales con pista, ordenadas', {}))
        if n <= 12:
            out.append(('columnas', 'Pocas categorías o periodos: columnas con una resaltada', {'resaltar': -1}))
        out.append(('barras', 'Ranking con pista de fondo; más de 10 filas se agrupan en "Otros"', {}))
        if 2 <= n <= 5:
            out.append(('barras_radiales', 'Hasta 5 porcentajes que no están parejos', {}))
    elif obj == 'tendencia':
        if r.get('dos_momentos'):
            out.append(('pendiente', 'Solo dos momentos: pendiente en lugar de línea', {}))
        if k > 4:
            out.append((None, 'Más de 4 series: resalta una (planificado) o usa paneles pequeños (planificado)', {}))
        if n >= 7 or k > 1:
            out.append(('linea', 'Siete periodos o más, o varias series: línea con leyenda', {'minimo_cero': not r.get('negativos')}))
        if n <= 6 and k == 1:
            out.append(('columnas', 'Seis periodos o menos de una sola medida: columnas con el último resaltado', {'resaltar': -1}))
            out.append(('linea', 'Alternativa con área si importa la forma de la curva', {}))
        if r.get('meta') and n <= 12:
            out.append(('columnas', 'Contra una meta: columnas con la línea de referencia', {'referencias': '[(meta, "Meta")]'}))
        if r.get('diario'):
            out.append(('calendario', 'Un valor por día del mes', {}))
    elif obj == 'composicion':
        totales = r.get('totales') or 1
        if totales > 1:
            out.append(('apiladas', 'Varios totales partidos en lo mismo' + (' (al 100%: compara la mezcla)' if r.get('porcentaje') else ''),
                        {'porcentaje': bool(r.get('porcentaje'))}))
        else:
            if n <= 6:
                out.append(('segmentada', 'Un total en partes: la forma preferida (lectura lineal)', {}))
            if 2 <= n <= 5:
                out.append(('dona', 'Vistazo de 2 a 5 partes no parejas', {}))
            if n > 6:
                out.append(('treemap', 'Muchas partes: el treemap muestra la concentración', {}))
                out.append(('barras', 'Muchas partes: barras ordenadas se leen con precisión', {}))
    elif obj == 'distribucion':
        if r.get('grupos'):
            out.append(('crestas', 'Forma de la distribución por grupo', {}))
            out.append(('rango', 'Mínimo, 50% central y mediana por grupo', {}))
        if r.get('matriz'):
            out.append(('mapa_calor', 'Dos dimensiones (hora × día, curso × mes)', {}))
        if r.get('diario'):
            out.append(('calendario', 'Actividad de cada día del mes', {}))
        if (r.get('valores') or 0) >= 20 or not out:
            out.append(('histograma', 'Cuántos casos caen en cada rango', {}))
    elif obj == 'correlacion':
        out.append(('dispersion', 'Dos medidas por elemento' + (' con una tercera como tamaño' if r.get('tercera_medida') else ''),
                    {'tamanos': bool(r.get('tercera_medida')), 'tendencia': (r.get('valores') or n) >= 5}))
    elif obj == 'jerarquia':
        out.append(('treemap', 'Peso de cada elemento en el conjunto', {}))
        out.append(('barras', 'Si importa la precisión más que el vistazo', {}))
    elif obj == 'kpi':
        if r.get('porcentaje'):
            if r.get('de_cada'):
                out.append(('pictograma', 'La frase es "X de cada 10"', {}))
                out.append(('waffle', 'La frase es "X de cada 100"', {}))
            out.append(('anillo', 'Un porcentaje contra su total', {}))
            out.append(('medidor', 'Porcentaje en arco abierto', {}))
        out.append(('cifra', 'Cifra con variación y tendencia; siempre con periodo de comparación', {}))
    elif obj == 'progreso':
        if r.get('tareas'):
            out.append(('gantt', 'Tareas con inicio y fin, y la línea de hoy', {}))
        if r.get('hitos'):
            out.append(('linea_tiempo', 'Hitos u oleadas', {}))
        if r.get('meta'):
            out.append(('bala', 'Cada fila contra su meta', {}))
        out.append(('anillo', 'Un solo avance contra el total', {}))
    elif obj == 'flujo':
        if r.get('conciliacion'):
            out.append(('cascada', 'Del inicial al final, paso a paso', {}))
        out.append(('embudo', 'Etapas que se reducen, con la conversión escrita', {}))
    elif obj == 'financiero':
        if r.get('conciliacion'):
            out.append(('cascada', 'Puente de importes: inicio, altas, bajas y cierre', {}))
        if r.get('negativos'):
            out.append(('divergentes', 'Desviaciones contra presupuesto por categoría, con signo', {}))
            out.append(('cascada', 'Si los importes se encadenan de un total a otro, es un puente: cascada', {}))
        out.append(('columnas', 'Importes por periodo con formato de moneda', {'formato': "formatos(locale, moneda)['moneda_compacta']"}))
        out.append(('linea', 'Importes en el tiempo', {}))
    elif obj == 'estadistico':
        if r.get('grupos'):
            out.append(('rango', 'Mediana y 50% central por grupo', {}))
        out.append(('histograma', 'Forma de la distribución, con n anotado', {}))
        out.append(('dispersion', 'Relación entre dos medidas con r', {'tendencia': True}))
    elif obj == 'geografico':
        out.append(('barras', 'No hay mapa nativo en el kit: barras ordenadas por región. Un mapa, solo como imagen y con tabla', {}))
    return out


def elegir(objetivo, **rasgos):
    """Propuestas ordenadas para el objetivo dado. rasgos: categorias, series, totales, valores, negativos,
    dos_momentos, meta, porcentaje, de_cada, grupos, matriz, diario, tercera_medida, tareas, hitos,
    conciliacion, nombres_largos."""
    obj = SINONIMOS.get(objetivo.lower(), objetivo.lower())
    cat = _catalogo()
    if obj not in cat['categorias']:
        raise ValueError('Objetivo desconocido: %s. Usa uno de: %s' % (objetivo, ', '.join(cat['categorias'])))
    disenos = cat['graficas']
    disponibles = {g['funcion_pptx'] for g in disenos if g['estado'] in ('implementada', 'equivalente') and g['funcion_pptx']}
    vistos, out = set(), []
    for funcion, razon, opciones in _candidatos(obj, rasgos):
        if funcion is None:
            out.append({'funcion': None, 'razon': razon})
            continue
        if funcion in vistos or funcion not in disponibles:
            continue
        vistos.add(funcion)
        ref = next((g for g in disenos if g['funcion_pptx'] == funcion and g['estado'] == 'implementada' and g['voto'] == 'si'), None) \
            or next(g for g in disenos if g['funcion_pptx'] == funcion)
        out.append({'funcion': funcion, 'razon': razon, 'opciones': opciones, 'diseno': ref['id'], 'nombre': ref['nombre'],
                    'ejemplo': ref['ejemplo'], 'limitaciones': ref['limitaciones'], 'accesibilidad': ref['accesibilidad']})
    if not [o for o in out if o.get('funcion')]:
        plan = [g for g in disenos if g['categoria'] == obj and g['estado'] == 'planificada']
        out.append({'funcion': None, 'razon': 'Ninguna gráfica del kit encaja. ' +
                    ('Diseños aprobados por portar: ' + ', '.join('%s (%s)' % (g['nombre'], g['id']) for g in plan[:3])
                     if plan else cat.get('sin_diseno', {}).get(obj, 'Considera una tabla o una cifra.'))})
    return out


def rasgos_de_serie(serie):
    """Rasgos de una serie de un dataset normalizado (schemas/datos.schema.json)."""
    puntos = serie.get('puntos', [])
    ys = [p.get('y') for p in puntos if p.get('y') is not None]
    return {'categorias': len(puntos), 'series': 1, 'negativos': any(v < 0 for v in ys),
            'nombres_largos': any(len(str(p.get('x', ''))) > 18 for p in puntos), 'valores': len(ys)}


def main():
    ap = argparse.ArgumentParser(description='Propone la gráfica del kit según el objetivo y los datos.')
    ap.add_argument('objetivo', nargs='?', help='comparacion, tendencia, distribucion, correlacion, composicion, jerarquia, '
                                                'kpi, progreso, flujo, geografico, financiero o estadistico')
    ap.add_argument('--categorias', type=int)
    ap.add_argument('--series', type=int)
    ap.add_argument('--totales', type=int)
    ap.add_argument('--valores', type=int)
    for b in ('negativos', 'dos_momentos', 'meta', 'porcentaje', 'de_cada', 'grupos', 'matriz', 'diario', 'tercera_medida',
              'tareas', 'hitos', 'conciliacion', 'nombres_largos'):
        ap.add_argument('--' + b.replace('_', '-'), dest=b, action='store_true')
    ap.add_argument('--serie', help='archivo.json:id_serie de un dataset normalizado; el objetivo se toma de la serie')
    a = ap.parse_args()
    rasgos = {k: v for k, v in vars(a).items() if k not in ('objetivo', 'serie') and v}
    objetivo = a.objetivo
    if a.serie:
        ruta, sid = a.serie.rsplit(':', 1)
        with open(ruta, encoding='utf-8') as f:
            ds = json.load(f)
        serie = next(s for s in ds['series'] if s['id'] == sid)
        rasgos = {**rasgos_de_serie(serie), **rasgos}
        objetivo = objetivo or serie.get('objetivo') or ('tendencia' if serie.get('tipo') == 'temporal' else 'comparacion')
    if not objetivo:
        ap.error('falta el objetivo')
    for i, o in enumerate(elegir(objetivo, **rasgos), start=1):
        if o['funcion']:
            print('%d. %s  (%s, %s)\n   %s\n   %s' % (i, o['funcion'], o['diseno'], o['nombre'], o['razon'], o['ejemplo'] or ''))
            if o.get('limitaciones'):
                print('   Limitación:', o['limitaciones'])
        else:
            print('%d. %s' % (i, o['razon']))


if __name__ == '__main__':
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    main()
