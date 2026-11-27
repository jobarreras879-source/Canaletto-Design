# -*- coding: utf-8 -*-
"""Valida un dataset normalizado (schemas/datos.schema.json) y revisa su calidad. Nunca modifica los datos.

    python datos/scripts/validar_datos.py datos/ejemplos/aurora_ventas.json

Revisa, además del esquema:
  - valores que faltan (null): se reportan con su posición, porque una gráfica no puede inventarlos;
  - negativos en medidas que no los admiten (personas, horas, conteos);
  - porcentajes fuera de 0–1 (¿vienen en 0–100?);
  - x repetidas dentro de una serie;
  - KPI sin valor anterior (no se puede escribir "subió" ni "bajó");
  - textos con correos o teléfonos (el contrato no admite datos personales).
Sale con código 1 si hay errores (esquema o datos personales) y 0 si solo hay avisos.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(SKILL, 'nucleo', 'scripts'))

import esquemas  # noqa: E402

CONTEOS = {'personas', 'usuarios', 'inscripciones', 'cursos', 'horas', 'h', 'tickets', 'pedidos', 'unidades', 'visitas', 'sesiones'}
PERSONAL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+|(\+\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]\d{3,4}[\s.-]\d{3,4}\b')


def _textos(x):
    # solo los textos: una cifra grande no es un teléfono
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _textos(v)
    elif isinstance(x, list):
        for v in x:
            yield from _textos(v)


def revisar(ds):
    """(errores, avisos) sin tocar el dataset."""
    errores, motor = esquemas.validar(ds, 'datos')
    avisos = []
    if errores:
        return errores, avisos
    for k in ds.get('kpis', []):
        if k['valor'] is None:
            avisos.append('KPI "%s": sin valor; se muestra como "sin dato", no como 0.' % k['id'])
        if k.get('anterior') is None and k['valor'] is not None:
            avisos.append('KPI "%s": sin valor anterior; no se puede escribir variación.' % k['id'])
        if k.get('formato') == 'pct':
            for nombre in ('valor', 'anterior', 'meta'):
                v = k.get(nombre)
                if v is not None and not (0 <= v <= 1.5):
                    avisos.append('KPI "%s": %s = %s con formato pct; ¿viene en 0–100 en lugar de 0–1?' % (k['id'], nombre, v))
        if (k.get('unidad') or '').lower() in CONTEOS and k['valor'] is not None and k['valor'] < 0:
            avisos.append('KPI "%s": valor negativo en una medida de %s.' % (k['id'], k['unidad']))
    for s in ds.get('series', []):
        xs = [p['x'] for p in s['puntos']]
        repetidas = sorted({str(x) for x in xs if xs.count(x) > 1 and not s['puntos'][0].get('grupo')})
        if repetidas:
            avisos.append('Serie "%s": x repetidas (%s).' % (s['id'], ', '.join(repetidas[:5])))
        nulos = [str(p['x']) for p in s['puntos'] if p.get('y') is None]
        if nulos:
            avisos.append('Serie "%s": %d puntos sin dato (%s). Las gráficas los marcan "s/d" o cortan la línea.'
                          % (s['id'], len(nulos), ', '.join(nulos[:5])))
        if (s.get('unidad') or '').lower() in CONTEOS:
            neg = [str(p['x']) for p in s['puntos'] if (p.get('y') or 0) < 0]
            if neg:
                avisos.append('Serie "%s": negativos en una medida de %s (%s).' % (s['id'], s['unidad'], ', '.join(neg[:5])))
        if s.get('formato') == 'pct':
            fuera = [str(p['x']) for p in s['puntos'] if p.get('y') is not None and not (0 <= p['y'] <= 1.5)]
            if fuera:
                avisos.append('Serie "%s": porcentajes fuera de 0–1 (%s).' % (s['id'], ', '.join(fuera[:5])))
        if not s['puntos']:
            avisos.append('Serie "%s": vacía.' % s['id'])
    for texto in _textos({k: v for k, v in ds.items() if k != 'fuente'}):
        m = PERSONAL.search(texto)
        if m:
            errores.append('El dataset parece tener datos personales ("%s..."). El contrato no los admite.' % m.group(0)[:12])
            break
    return errores, avisos


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding='utf-8') as f:
        ds = json.load(f)
    err, av = revisar(ds)
    print('== %s  (%d KPI, %d series)' % (os.path.basename(sys.argv[1]), len(ds.get('kpis', [])), len(ds.get('series', []))))
    for e in err:
        print('  ✗', e)
    for a in av:
        print('  !', a)
    if not err and not av:
        print('  Sin problemas.')
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
