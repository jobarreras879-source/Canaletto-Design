# -*- coding: utf-8 -*-
"""Rutas y utilidades compartidas por las pruebas.

La skill se busca en skills/reportes-plataforma del repositorio, o en la carpeta que diga CANALETTO_SKILL
(para probar una copia instalada o la carpeta de trabajo del autor).
"""
import os
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SKILL = os.path.abspath(os.environ.get('CANALETTO_SKILL') or os.path.join(REPO, 'skills', 'reportes-plataforma'))
for sub in ('graficas/scripts', 'nucleo/scripts', 'datos/scripts', 'revision/scripts', 'motor/scripts',
            'integraciones/csv', 'integraciones/talentlms', 'dashboards/scripts', 'presentaciones/scripts'):
    ruta = os.path.join(SKILL, *sub.split('/'))
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

TMP = tempfile.mkdtemp(prefix='canaletto_pruebas_')


def ruta(*partes):
    return os.path.join(SKILL, *partes)


def deck_vacio():
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    return prs, prs.slides.add_slide(prs.slide_layouts[6])


def frontmatter(texto):
    """Lector mínimo del frontmatter YAML de SKILL.md (claves simples y un nivel de anidación)."""
    if not texto.startswith('---\n'):
        raise ValueError('SKILL.md no empieza con ---')
    fin = texto.index('\n---', 4)
    datos, actual = {}, None
    for linea in texto[4:fin].split('\n'):
        if not linea.strip():
            continue
        if linea.startswith('  ') and actual:
            k, v = linea.strip().split(':', 1)
            datos[actual][k.strip()] = v.strip().strip('"')
        else:
            k, v = linea.split(':', 1)
            v = v.strip()
            if v == '':
                datos[k.strip()] = {}
                actual = k.strip()
            else:
                datos[k.strip()] = v
                actual = None
    return datos, texto[fin + 4:]
