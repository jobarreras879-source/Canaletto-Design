# -*- coding: utf-8 -*-
"""Rutas de la skill y configuracion por cliente (clientes/<id>.json)."""
import glob
import json
import os

from .util import clave, mes_titulo, mes_nombre

SKILL = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def _raiz_proyecto(desde):
    """Carpeta que contiene a .claude (<proyecto>), sin importar cuántos niveles haya.

    El motor vive en <raiz>/.claude/skills/reportes-plataforma/motor; antes vivía un nivel
    más arriba. Buscar .claude hace que siga funcionando si la skill se vuelve a mover.
    """
    p = desde
    while True:
        padre = os.path.dirname(p)
        if os.path.basename(p) in ('.claude', '.agents'):
            return padre
        if padre == p:
            return os.path.abspath(os.path.join(desde, '..', '..', '..', '..'))
        p = padre


def _raiz():
    """REPORTE_RAIZ manda. Si la skill está en un proyecto (<proyecto>/.claude/skills/...), la raíz es ese
    proyecto. Si está instalada global (~/.claude/skills/...), la raíz es la carpeta desde donde se corre."""
    if os.environ.get('REPORTE_RAIZ'):
        return os.environ['REPORTE_RAIZ']
    raiz = _raiz_proyecto(SKILL)
    casa = os.path.abspath(os.path.expanduser('~'))
    if os.path.normcase(os.path.abspath(raiz)) == os.path.normcase(casa):
        return os.getcwd()
    return raiz


RAIZ = _raiz()
CLIENTES = os.path.join(SKILL, 'clientes')
PLANTILLA_BASE = os.path.join(SKILL, 'assets', 'plantilla', 'Plantilla_Reporte_TalentLMS_corregida.xlsx')
GENERADOS = os.path.join(SKILL, 'assets', 'generados')


def todos():
    out = []
    for p in sorted(glob.glob(os.path.join(CLIENTES, '*.json'))):
        with open(p, encoding='utf-8') as f:
            out.append(json.load(f))
    return out


def cargar(nombre):
    """Busca por id, nombre visible o carpeta, sin importar mayusculas ni acentos."""
    k = clave(nombre)
    for c in todos():
        if k in (clave(c['id']), clave(c['nombre']), clave(c['carpeta'])):
            return c
    for c in todos():             # coincidencia parcial ("cliente_g", "cliente_b", ...)
        if k in clave(c['nombre']) or k in clave(c['marca'].get('titulo', '')):
            return c
    raise SystemExit('No hay configuracion para "%s". Clientes: %s\n'
                     'Para uno nuevo copia clientes/_plantilla_cliente.json.ejemplo a clientes/<id>.json.'
                     % (nombre, ', '.join(c['id'] for c in todos())))


def dominios_de_otros(cfg):
    return {c['dominio'] for c in todos() if c['id'] != cfg['id'] and c.get('dominio')}


def carpeta_cliente(cfg):
    return os.path.join(RAIZ, cfg['carpeta'])


def nombre_salida(cfg, tipo, anio, mes):
    patron = cfg['salida'][tipo]
    return patron.format(Mes=mes_titulo(mes), mes=mes_nombre(mes), anio=anio,
                         Nombre=cfg['nombre'].replace(' ', ''))
