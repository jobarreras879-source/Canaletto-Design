# -*- coding: utf-8 -*-
"""Integración TalentLMS: convierte el datos_AAAA_MM.json del motor en un dataset normalizado.

    python integraciones/talentlms/talentlms_a_datos.py "<carpeta del mes>/_reporte/datos_2026_10.json" --salida datos.json

El motor (motor/scripts/reporte.py datos) sigue siendo el que lee los exportes de TalentLMS y calcula las
cifras; este adaptador solo traduce su resultado al contrato común (schemas/datos.schema.json) para que
los dashboards y las presentaciones genéricas lo usen sin saber de TalentLMS.

Privacidad: no copia nombres, correos ni el detalle por persona (top_usuarios, detalle). El dataset que
sale contiene datos del cliente: guárdalo en su carpeta, nunca en el repositorio.
"""
import argparse
import datetime
import json
import sys

KPIS = [  # (clave del motor, id, nombre, unidad, formato)
    ('registrados', 'registrados', 'Usuarios registrados', 'usuarios', 'num'),
    ('activos', 'activos', 'Usuarios activos', 'usuarios', 'num'),
    ('nuevos', 'nuevos', 'Usuarios nuevos', 'usuarios', 'num'),
    ('completados', 'completados', 'Cursos completados', 'inscripciones', 'num'),
    ('horas', 'horas', 'Horas de formación', 'horas', 'horas'),
    ('adopcion', 'adopcion', 'Adopción', '%', 'pct'),
    ('prom_horas_usuario', 'horas_por_usuario', 'Horas por usuario activo', 'horas', 'decimal'),
]


def convertir(d):
    act, ant = d.get('actual', {}), d.get('anterior', {})
    kpis = []
    for clave, kid, nombre, unidad, fmt in KPIS:
        if clave not in act:
            continue
        k = {'id': kid, 'nombre': nombre, 'valor': act.get(clave), 'unidad': unidad, 'formato': fmt, 'subir_es_bueno': True}
        if ant.get(clave) is not None:
            k['anterior'] = ant[clave]
        kpis.append(k)
    series = []
    if d.get('top_cursos'):
        series.append({'id': 'finalizaciones_por_curso', 'nombre': 'Cursos con más finalizaciones', 'tipo': 'categorica',
                       'objetivo': 'comparacion', 'unidad': 'inscripciones',
                       'puntos': [{'x': c, 'y': n} for c, n in d['top_cursos']]})
    estados = [('Completados', act.get('inscripciones_completadas', act.get('completados'))),
               ('En progreso', act.get('en_progreso')), ('Sin iniciar', act.get('no_iniciados'))]
    if any(v is not None for _, v in estados):
        series.append({'id': 'estado_inscripciones', 'nombre': 'Estado de las inscripciones', 'tipo': 'composicion',
                       'objetivo': 'composicion', 'unidad': 'inscripciones', 'puntos': [{'x': n, 'y': v} for n, v in estados]})
    if d.get('horas_curso'):
        series.append({'id': 'horas_por_curso', 'nombre': 'Horas por curso', 'tipo': 'categorica', 'objetivo': 'comparacion',
                       'unidad': 'horas', 'formato': 'horas', 'puntos': [{'x': c, 'y': round(h, 1)} for c, h, _ in d['horas_curso'][:10]]})
    notas = [n for n in d.get('notas', []) if n.get('actual') is not None]
    if notas:
        series.append({'id': 'notas_por_curso', 'nombre': 'Nota promedio por curso', 'tipo': 'categorica', 'objetivo': 'comparacion',
                       'unidad': 'puntos', 'puntos': [{'x': n['curso'], 'y': round(n['actual'], 1), 'y2': n.get('anterior')} for n in notas[:10]]})
    anio, mes = d.get('anio'), d.get('mes')
    return {'version': 1, 'titulo': '%s · %s %s' % (d.get('nombre', ''), d.get('mes_nombre', ''), anio or ''),
            'fuente': {'tipo': 'talentlms', 'descripcion': 'Motor de reportes (datos_%s_%02d.json)' % (anio, mes or 0),
                       'generado': datetime.date.today().isoformat()},
            'periodo': {'etiqueta': '%s %s' % (d.get('mes_nombre', ''), anio or ''),
                        'anterior': '%s %s' % (d.get('mes_ant_nombre', ''), d.get('anio_ant', '')) if d.get('mes_ant_nombre') else None},
            'formato': {'locale': 'es-MX', 'moneda': 'MXN'},
            'kpis': kpis, 'series': series,
            'notas': ['Alertas del motor: %d (ver datos_AAAA_MM.json)' % len(d.get('alertas', []))] if d.get('alertas') else []}


def main():
    ap = argparse.ArgumentParser(description='datos_AAAA_MM.json del motor -> dataset normalizado')
    ap.add_argument('datos')
    ap.add_argument('--salida', required=True)
    a = ap.parse_args()
    with open(a.datos, encoding='utf-8') as f:
        ds = convertir(json.load(f))
    with open(a.salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(ds, f, ensure_ascii=False, indent=1)
    print('Dataset:', a.salida, '| %d KPI, %d series' % (len(ds['kpis']), len(ds['series'])))


if __name__ == '__main__':
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    main()
