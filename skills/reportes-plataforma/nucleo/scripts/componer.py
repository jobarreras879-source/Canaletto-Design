# -*- coding: utf-8 -*-
"""Piezas compartidas por dashboards/ y presentaciones/: de un dataset normalizado a diapositivas.

  - dibujar_serie(): traduce una serie del dataset a la llamada de la gráfica que le corresponde;
  - fila_cifras(): KPI en tarjetas, con variación solo si hay periodo anterior;
  - encabezado() y pie(): título, periodo, fuente y número, en la retícula del perfil.
Nada aquí inventa datos: un valor null se dibuja como "s/d" o corta la línea, y un KPI sin anterior no
lleva variación.
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))

from graficas import DatosNoValidos, formatos, numero  # noqa: E402

LIENZO_W, LIENZO_H = 10.0, 5.625


def fmt_de(ds, perfil, formato):
    """Función de formato para 'num', 'pct', 'moneda', 'horas' o 'decimal' según el idioma del dataset o del perfil."""
    loc = (ds.get('formato') or {}).get('locale') or perfil['formato'].get('locale', 'es-MX')
    mon = (ds.get('formato') or {}).get('moneda') or perfil['formato'].get('moneda', 'MXN')
    f = formatos(loc, mon)
    if formato == 'pct':
        return lambda v: f['pct'](v, 1 if abs(v) < 0.1 and v != 0 else 0)
    if formato == 'moneda':
        return f['moneda_compacta']
    if formato == 'horas':
        return lambda v: numero(v, 0 if float(v).is_integer() or abs(v) >= 100 else 1, loc) + ' h'
    if formato == 'decimal':
        return lambda v: numero(v, 1, loc)
    return f['num']


def serie(ds, sid):
    for s in ds['series']:
        if s['id'] == sid:
            return s
    raise SystemExit('El dataset no tiene la serie "%s". Series: %s' % (sid, ', '.join(s['id'] for s in ds['series'])))


def kpi(ds, kid):
    for k in ds['kpis']:
        if k['id'] == kid:
            return k
    raise SystemExit('El dataset no tiene el KPI "%s". KPI: %s' % (kid, ', '.join(k['id'] for k in ds['kpis'])))


def elegir_funcion(s):
    """Función del kit para una serie, con el selector de graficas/ (objetivo y rasgos de la serie)."""
    from selector import elegir, rasgos_de_serie
    porta = {'plan': 'gantt', 'etapas': 'cascada' if any(p.get('grupo') == 'total' for p in s['puntos']) else 'embudo',
             'relacion': 'dispersion', 'distribucion': 'histograma', 'composicion': 'segmentada'}
    if s['tipo'] in porta:
        return porta[s['tipo']]
    if any(p.get('y2') is not None for p in s['puntos']) and s.get('objetivo') == 'progreso':
        return 'bala'
    objetivo = s.get('objetivo') or ('tendencia' if s['tipo'] == 'temporal' else 'comparacion')
    rasgos = rasgos_de_serie(s)
    for o in elegir(objetivo, **rasgos):
        if o.get('funcion'):
            return o['funcion']
    return 'barras'


def dibujar_serie(g, sl, x, y, w, h, ds, perfil, s, funcion=None, opciones=None):
    """Dibuja la serie s con la función indicada (o la que elija el selector). Devuelve el nombre usado."""
    funcion = funcion or elegir_funcion(s)
    op = dict(opciones or {})
    fmt = fmt_de(ds, perfil, s.get('formato') or 'num')
    pts = s['puntos']
    xs = [str(p['x']) for p in pts]
    ys = [p.get('y') for p in pts]
    if funcion == 'columnas':
        op.setdefault('resaltar', -1 if s['tipo'] == 'temporal' else None)
        g.columnas(sl, x, y, w, h, xs, ys, formato=fmt, **op)
    elif funcion == 'linea':
        g.linea(sl, x, y, w, h, xs, [(s['nombre'], ys)], formato=fmt, minimo_cero=not any((v or 0) < 0 for v in ys), **op)
    elif funcion in ('barras', 'piruletas', 'divergentes'):
        getattr(g, funcion)(sl, x, y, w, h, xs, ys, **({'formato': fmt} if funcion != 'divergentes' else {}), **op)
    elif funcion in ('segmentada', 'dona', 'treemap', 'embudo', 'barras_radiales'):
        partes = [(a, b) for a, b in zip(xs, ys) if b is not None]
        if len(partes) != len(xs):
            raise DatosNoValidos('%s: la serie "%s" tiene partes sin dato; un total no se puede partir con huecos.' % (funcion, s['id']))
        if funcion == 'segmentada':
            g.segmentada(sl, x, y + max(0, h / 2 - 0.4), w, partes, formato=fmt, **op)
        elif funcion == 'dona':
            g.dona(sl, x, y, min(w * 0.45, h), partes, formato=fmt, **op)
        elif funcion == 'barras_radiales':
            g.barras_radiales(sl, x, y, min(w, h), partes, **op)
        else:
            getattr(g, funcion)(sl, x, y, w, h, partes, formato=fmt, **op)
    elif funcion == 'bala':
        metas = [p.get('y2') for p in pts]
        meta = metas if all(m is not None for m in metas) else op.pop('meta')
        g.bala(sl, x, y, w, h, xs, ys, meta, formato=fmt, **op)
    elif funcion == 'histograma':
        loc = (ds.get('formato') or {}).get('locale') or perfil['formato'].get('locale', 'es-MX')
        unidad = ' h' if s.get('formato') == 'horas' or s.get('unidad') == 'horas' else ''
        op.setdefault('formato_clase', lambda v: numero(v, 0 if float(v).is_integer() else 1, loc) + unidad)
        g.histograma(sl, x, y, w, h, ys, **op)
    elif funcion == 'dispersion':
        puntos = [(str(p['x']), p['y'], p['y2']) + ((p['z'],) if p.get('z') is not None else ()) for p in pts]
        op.setdefault('tamanos', all(len(t) == 4 for t in puntos))
        for eje in ('formato_x', 'formato_y'):           # las opciones pueden nombrar el formato: "pct", "moneda"...
            if isinstance(op.get(eje), str):
                op[eje] = fmt_de(ds, perfil, op[eje])
        if 'formato_y' not in op:                        # la segunda medida entre 0 y 1 es una tasa: se escribe en %
            y2s = [p['y2'] for p in pts if p.get('y2') is not None]
            if y2s and all(0 <= v <= 1 for v in y2s):
                op['formato_y'] = fmt_de(ds, perfil, 'pct')
        op.setdefault('formato_x', fmt)
        g.dispersion(sl, x, y, w, h, puntos, **op)
    elif funcion == 'gantt':
        g.gantt(sl, x, y, w, h, [(str(p['x']), p['y'], p['y2']) for p in pts], **op)
    elif funcion == 'cascada':
        pasos = [(str(p['x']), p['y'], p.get('grupo') or 'delta') for p in pts]
        g.cascada(sl, x, y, w, h, pasos, formato=fmt, **op)
    elif funcion == 'pendiente':
        g.pendiente(sl, x, y, w, h, xs, ys, [p.get('y2') for p in pts], formato=fmt, **op)
    elif funcion == 'calendario':
        g.calendario(sl, x, y, w, h, **op)
    else:
        raise SystemExit('La función "%s" no tiene traducción desde una serie todavía.' % funcion)
    return funcion


def delta_de(k):
    """Variación de un KPI: relativa para cifras, en puntos para porcentajes. None si no hay anterior."""
    if k.get('valor') is None or k.get('anterior') in (None, 0):
        return None, None
    if k.get('formato') == 'pct':
        d = k['valor'] - k['anterior']
        return d, (lambda v: numero(abs(v) * 100, 1) + ' pp')
    return (k['valor'] - k['anterior']) / abs(k['anterior']), None


def fila_cifras(g, sl, x, y, w, h, ds, perfil, ids, tendencias=None, separacion=0.25, size_max=None):
    """KPI en una fila de tarjetas iguales. Un KPI sin valor muestra "s/d"."""
    ks = [kpi(ds, i) for i in ids]
    n = len(ks)
    if n == 0:
        return
    ancho = (w - separacion * (n - 1)) / n
    mes_ant = ds['periodo']['anterior'].split(' ')[0] if ds['periodo'].get('anterior') else None
    periodo = ('vs ' + (mes_ant if g.idioma == 'en' else mes_ant.lower())) if mes_ant else None   # en inglés, mes con mayúscula
    tarjetas = []
    for k in ks:
        fmt = fmt_de(ds, perfil, k.get('formato') or 'num')
        valor = fmt(k['valor']) if k.get('valor') is not None else g.t('sd')
        tend = (tendencias or {}).get(k['id']) or k.get('tendencia')
        tarjetas.append((k, valor, tend))
    # un solo tamaño de cifra para toda la fila: el que cabe en la tarjeta más apretada (con o sin tendencia)
    size = size_max or (30 if n >= 4 else 36)
    minimo = 18
    avisos = []
    for i, (k, valor, tend) in enumerate(tarjetas):
        con_tend = bool(tend) and len([v for v in tend if v is not None]) > 1
        if con_tend and g._ancho(valor, minimo, True) > ancho * 0.56:
            tarjetas[i] = (k, valor, None)                 # la cifra manda: sin espacio, la tendencia se quita
            con_tend = False
            avisos.append('La tendencia de "%s" no cabe junto a la cifra %s; se omitió. Usa menos KPI o un panel de línea.'
                          % (k['nombre'], valor))
        disponible = ancho * (0.56 if con_tend else 1.0)
        while size > minimo and g._ancho(valor, size, True) > disponible:
            size -= 1
    for i, (k, valor, tend) in enumerate(tarjetas):
        d, fd = delta_de(k)
        g.cifra(sl, x + i * (ancho + separacion), y, ancho, h, valor, k['nombre'], delta=d, periodo=periodo if d is not None else None,
                subir_es_bueno=k.get('subir_es_bueno', True), tendencia=tend, formato_delta=fd, size_max=size)
    return avisos


def fondo(sl, perfil):
    from pptx.dml.color import RGBColor
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = RGBColor.from_string(perfil['color'].get('fondo') or 'FFFFFF')


def encabezado(g, sl, perfil, titulo, subtitulo=None, derecha=None):
    """Título (con tracking de apple-design §15 si pasa de 20 pt) y una línea de contexto."""
    e = perfil['espaciado']
    t = perfil['tipografia']
    m = e['margen']
    ancho_der = 0
    if derecha:                                        # la caja de la derecha mide su texto (hasta 3.6 in)
        ancho_der = min(g._ancho(derecha, t['escala']['texto']) + 0.1, 3.6)
        derecha = g._recortar(derecha, ancho_der, t['escala']['texto'])
    ancho_tit = LIENZO_W - 2 * m - (ancho_der + 0.3 if derecha else 0)
    g._texto(sl.shapes, m, e['margen_superior'], ancho_tit, 0.42, g._recortar(titulo, ancho_tit, t['escala']['titulo'], cifra=True),
             t['escala']['titulo'], g.p['tinta'], cifra=True, anchor='t', fuente=t.get('titulos'))
    if subtitulo:
        g._texto(sl.shapes, m, e['margen_superior'] + 0.44, LIENZO_W - 2 * m, 0.24, subtitulo, t['escala']['texto'], g.p['tinta2'], anchor='t')
    if derecha:
        g._texto(sl.shapes, LIENZO_W - m - ancho_der, e['margen_superior'] + 0.06, ancho_der, 0.24, derecha, t['escala']['texto'],
                 g.p['tinta2'], align='r', anchor='t')


def pie(g, sl, perfil, izquierda, numero_pagina=None):
    e = perfil['espaciado']
    m = e['margen']
    nota = perfil['tipografia']['escala']['nota']
    g._texto(sl.shapes, m, e['pie_y'], LIENZO_W - 2 * m - 0.6, 0.2, g._recortar(izquierda, LIENZO_W - 2 * m - 0.6, nota), nota,
             g.p['tinta3'], anchor='t')
    if numero_pagina is not None:
        g._texto(sl.shapes, LIENZO_W - m - 0.5, e['pie_y'], 0.5, 0.2, str(numero_pagina), nota, g.p['tinta3'], align='r', anchor='t')


def rotulo(g, sl, perfil, x, y, w, txt):
    g._texto(sl.shapes, x, y, w, 0.22, g._recortar(txt, w, perfil['tipografia']['escala']['subtitulo'] - 2),
             perfil['tipografia']['escala']['subtitulo'] - 2, g.p['tinta2'], anchor='t')


FUENTE = {'es': ('Fuente', 'datos ficticios'), 'en': ('Source', 'fictional data'), 'pt': ('Fonte', 'dados fictícios')}


def texto_fuente(ds, idioma='es'):
    f = ds['fuente']
    rot, ficticio = FUENTE.get(idioma, FUENTE['es'])
    txt = '%s: %s' % (rot, f.get('descripcion') or f['tipo'])
    if f.get('ficticio'):
        txt += ' · ' + ficticio
    return txt
