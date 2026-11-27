# -*- coding: utf-8 -*-
"""Validación de los JSON de Canaletto contra schemas/*.schema.json.

Usa `jsonschema` si está instalado (pip install jsonschema). Si no, hace una revisión mínima de tipos y
campos obligatorios para no bloquear el trabajo, y lo dice en el resultado.
"""
import json
import os

SKILL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CARPETA = os.path.join(SKILL, 'schemas')


def esquema(nombre):
    with open(os.path.join(CARPETA, nombre + '.schema.json'), encoding='utf-8') as f:
        return json.load(f)


def _minimo(dato, sch, ruta='$'):
    """Revisión de respaldo: required, type y enum, recursiva en objetos y listas."""
    errores = []
    tipos = {'object': dict, 'array': list, 'string': str, 'number': (int, float), 'integer': int, 'boolean': bool}
    t = sch.get('type')
    if isinstance(t, str) and t in tipos and not isinstance(dato, tipos[t]):
        return ['%s: se esperaba %s' % (ruta, t)]
    if 'enum' in sch and dato not in sch['enum']:
        errores.append('%s: %r no está en %s' % (ruta, dato, sch['enum']))
    if isinstance(dato, dict):
        for r in sch.get('required', []):
            if r not in dato:
                errores.append('%s: falta "%s"' % (ruta, r))
        for k, v in dato.items():
            if k in sch.get('properties', {}):
                errores += _minimo(v, sch['properties'][k], ruta + '.' + k)
    if isinstance(dato, list) and isinstance(sch.get('items'), dict):
        for i, v in enumerate(dato):
            errores += _minimo(v, sch['items'], '%s[%d]' % (ruta, i))
    return errores


def validar(dato, nombre):
    """Lista de errores (vacía si es válido) y el motor usado ('jsonschema' o 'minimo')."""
    sch = esquema(nombre)
    try:
        import jsonschema
    except ImportError:
        return _minimo(dato, sch), 'minimo'
    v = jsonschema.Draft202012Validator(sch)
    errores = ['%s: %s' % ('$' + ''.join('[%r]' % p if isinstance(p, int) else '.' + str(p) for p in e.absolute_path), e.message)
               for e in sorted(v.iter_errors(dato), key=lambda e: list(e.absolute_path))]
    return errores, 'jsonschema'
