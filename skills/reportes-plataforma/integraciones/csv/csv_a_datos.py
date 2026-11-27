# -*- coding: utf-8 -*-
"""Integración CSV: convierte uno o dos CSV en un dataset normalizado (schemas/datos.schema.json).

    python integraciones/csv/csv_a_datos.py --kpis kpis.csv --series series.csv --periodo "Octubre 2026" \
        --anterior "Septiembre 2026" --locale es-MX --moneda MXN --salida datos.json

kpis.csv (una fila por indicador):
    id,nombre,valor,anterior,meta,unidad,formato,subir_es_bueno
    ventas,Ventas del mes,1250000,1180000,1300000,MXN,moneda,si
series.csv (formato largo: una fila por punto):
    serie,nombre,tipo,objetivo,unidad,formato,x,y,y2,z,grupo
    ventas_mes,Ventas por mes,temporal,tendencia,MXN,moneda,may,980000,,,

Reglas: una celda vacía es null (sin dato), nunca 0. Los números se leen con los separadores del --locale
("1.234,5" en es-ES). Un valor que no se puede leer detiene la conversión y dice fila y columna: no se adivina.
Sirve igual para exportes de Excel o Google Sheets guardados como CSV (UTF-8).
"""
import argparse
import csv
import datetime
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))

from graficas import LOCALES  # noqa: E402


def numero(txt, locale, donde):
    """Lee un número con los separadores del idioma. '' -> None. Error claro si no se entiende."""
    t = (txt or '').strip()
    if t == '':
        return None
    miles, decimal = LOCALES.get(locale, (',', '.'))
    limpio = t.replace(' ', '').replace(' ', '').replace('−', '-')
    for s in ('$', '€', '£', 'R$', 'S/', '%'):
        limpio = limpio.replace(s, '')
    limpio = limpio.replace(miles, '').replace(decimal, '.')
    try:
        v = float(limpio)
    except ValueError:
        raise SystemExit('No pude leer "%s" como número en %s (locale %s). Corrige el CSV; no se adivinan valores.'
                         % (txt, donde, locale))
    if t.endswith('%'):
        v /= 100.0
    return int(v) if v.is_integer() and decimal not in t and '.' not in limpio else v


def _si(txt):
    return (txt or '').strip().lower() in ('si', 'sí', 'true', '1', 'yes', 'x')


def _leer(ruta):
    with open(ruta, encoding='utf-8-sig', newline='') as f:
        muestra = f.read(4096)
        f.seek(0)
        dialecto = csv.Sniffer().sniff(muestra, delimiters=',;\t') if muestra else csv.excel
        return list(csv.DictReader(f, dialect=dialecto))


def convertir(kpis_csv=None, series_csv=None, periodo='', anterior=None, locale='es-MX', moneda='MXN', titulo='',
              descripcion='', ficticio=False):
    ds = {'version': 1, 'titulo': titulo or periodo, 'fuente': {'tipo': 'csv', 'descripcion': descripcion or 'CSV',
                                                                  'generado': datetime.date.today().isoformat()},
          'periodo': {'etiqueta': periodo, 'anterior': anterior}, 'formato': {'locale': locale, 'moneda': moneda},
          'kpis': [], 'series': []}
    if ficticio:
        ds['fuente']['ficticio'] = True
    if kpis_csv:
        for i, f in enumerate(_leer(kpis_csv), start=2):
            k = {'id': f['id'].strip(), 'nombre': f['nombre'].strip(),
                 'valor': numero(f.get('valor'), locale, '%s fila %d, valor' % (kpis_csv, i))}
            for campo in ('anterior', 'meta'):
                if f.get(campo, '').strip():
                    k[campo] = numero(f[campo], locale, '%s fila %d, %s' % (kpis_csv, i, campo))
            for campo in ('unidad', 'formato'):
                if f.get(campo, '').strip():
                    k[campo] = f[campo].strip()
            if f.get('subir_es_bueno', '').strip():
                k['subir_es_bueno'] = _si(f['subir_es_bueno'])
            ds['kpis'].append(k)
    if series_csv:
        orden = []
        por_id = {}
        for i, f in enumerate(_leer(series_csv), start=2):
            sid = f['serie'].strip()
            if sid not in por_id:
                s = {'id': sid, 'nombre': (f.get('nombre') or sid).strip(), 'tipo': (f.get('tipo') or 'categorica').strip(),
                     'puntos': []}
                for campo in ('objetivo', 'unidad', 'formato'):
                    if (f.get(campo) or '').strip():
                        s[campo] = f[campo].strip()
                por_id[sid] = s
                orden.append(sid)
            punto = {'x': f['x'].strip(), 'y': numero(f.get('y'), locale, '%s fila %d, y' % (series_csv, i))}
            for campo in ('y2', 'z'):
                if (f.get(campo) or '').strip():
                    punto[campo] = numero(f[campo], locale, '%s fila %d, %s' % (series_csv, i, campo))
            if (f.get('grupo') or '').strip():
                punto['grupo'] = f['grupo'].strip()
            por_id[sid]['puntos'].append(punto)
        ds['series'] = [por_id[s] for s in orden]
    return ds


def main():
    ap = argparse.ArgumentParser(description='CSV -> dataset normalizado de Canaletto')
    ap.add_argument('--kpis')
    ap.add_argument('--series')
    ap.add_argument('--periodo', required=True)
    ap.add_argument('--anterior')
    ap.add_argument('--titulo', default='')
    ap.add_argument('--locale', default='es-MX')
    ap.add_argument('--moneda', default='MXN')
    ap.add_argument('--descripcion', default='')
    ap.add_argument('--ficticio', action='store_true', help='marca el dataset como datos inventados (demostraciones)')
    ap.add_argument('--salida', required=True)
    a = ap.parse_args()
    if not a.kpis and not a.series:
        ap.error('pasa --kpis, --series o ambos')
    ds = convertir(a.kpis, a.series, a.periodo, a.anterior, a.locale, a.moneda, a.titulo, a.descripcion, a.ficticio)
    sys.path.insert(0, os.path.join(SKILL, 'datos', 'scripts'))
    from validar_datos import revisar
    err, av = revisar(ds)
    with open(a.salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(ds, f, ensure_ascii=False, indent=1)
    print('Dataset:', a.salida, '| %d KPI, %d series' % (len(ds['kpis']), len(ds['series'])))
    for e in err:
        print('  ✗', e)
    for x in av:
        print('  !', x)
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
