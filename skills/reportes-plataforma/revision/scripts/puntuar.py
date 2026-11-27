# -*- coding: utf-8 -*-
"""Puntuación de un entregable sobre 100 con la rúbrica de revision/rubrica.md.

    python revision/scripts/puntuar.py --lint revision.json
    python revision/scripts/puntuar.py --lint revision.json --evaluacion evaluacion.json --perfil demo_aurora

Junta dos fuentes y nunca inventa la que falta:
  - automática: el resultado de lint_pptx.py (--lint) y, con --perfil, la revisión de contraste del perfil;
  - subjetiva: evaluacion.json, escrita por quien miró el render (Claude, bob o una persona):
        {"evaluador": "bob", "criterios": {"composicion": {"nota": 8, "motivo": "..."}, ...}}
    notas de 0 a 10.
Cada criterio toma la nota más baja entre lo automático y lo subjetivo (criterio conservador). Un criterio
sin ninguna fuente queda "sin evaluar" y no suma: el total se informa como parcial, con el peso evaluado.
"""
import argparse
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
sys.path.insert(0, os.path.join(SKILL, 'nucleo', 'scripts'))
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))

PESOS = {'exactitud': 20, 'composicion': 15, 'jerarquia': 10, 'legibilidad': 10, 'consistencia': 10,
         'identidad': 10, 'accesibilidad': 10, 'redaccion': 10, 'editabilidad': 5}
NOMBRES = {'exactitud': 'Exactitud de los datos', 'composicion': 'Composición visual', 'jerarquia': 'Jerarquía visual',
           'legibilidad': 'Legibilidad', 'consistencia': 'Consistencia', 'identidad': 'Identidad visual',
           'accesibilidad': 'Accesibilidad', 'redaccion': 'Calidad de redacción', 'editabilidad': 'Editabilidad'}
# qué hallazgos automáticos restan en cada criterio
LINT_A_CRITERIO = {'fuera': ['composicion'], 'margen': ['composicion', 'consistencia'], 'encimado': ['composicion', 'legibilidad'],
                   'letra': ['legibilidad', 'accesibilidad'], 'desborde': ['legibilidad', 'composicion'],
                   'alineacion': ['consistencia'], 'color': ['identidad', 'consistencia'], 'densidad': ['redaccion', 'jerarquia'],
                   'sospechoso': ['redaccion', 'exactitud'], 'vacia': ['composicion'], 'imagen_grafica': ['editabilidad']}
OBJETIVO = 90


def automatica(lint, perfil=None):
    """Notas automáticas (0–10) solo de los criterios que el lint puede medir."""
    notas = {c: 10.0 for c in ('composicion', 'legibilidad', 'consistencia', 'editabilidad')}
    detalle = {c: [] for c in PESOS}
    if perfil is not None:
        notas['identidad'] = 10.0
        notas['accesibilidad'] = 10.0
    for h in lint.get('hallazgos', []):
        casos = h.get('casos', 1)
        for c in LINT_A_CRITERIO.get(h['tipo'], []):
            if c not in notas and c not in ('redaccion', 'exactitud', 'jerarquia'):
                continue
            resta = (2.5 if h['severidad'] == 'error' else 0.75) * min(casos, 4) ** 0.5
            if c in notas:
                notas[c] = max(0.0, notas[c] - resta)
            detalle[c].append('D%02d %s: %s' % (h['diapositiva'], h['tipo'], h['mensaje'][:80]))
    if perfil is not None:
        from marca import revisar
        err, av = revisar(perfil)
        notas['accesibilidad'] = max(0.0, notas['accesibilidad'] - 3 * len(err) - 1 * len(av))
        detalle['accesibilidad'] += ['perfil: ' + x for x in err + av]
    return notas, detalle


def puntuar(lint=None, evaluacion=None, perfil=None):
    auto, detalle = automatica(lint, perfil) if lint else ({}, {c: [] for c in PESOS})
    subj = {k: float(v['nota']) for k, v in (evaluacion or {}).get('criterios', {}).items() if v.get('nota') is not None}
    filas, total, peso_eval = [], 0.0, 0
    for c, peso in PESOS.items():
        fuentes = []
        if c in auto:
            fuentes.append(('automática', auto[c]))
        if c in subj:
            fuentes.append(('subjetiva', max(0.0, min(10.0, subj[c]))))
        if fuentes:
            nota = min(v for _, v in fuentes)
            total += nota / 10.0 * peso
            peso_eval += peso
        else:
            nota = None
        filas.append({'criterio': c, 'nombre': NOMBRES[c], 'peso': peso, 'nota': nota, 'fuentes': [f for f, _ in fuentes],
                      'motivo': (evaluacion or {}).get('criterios', {}).get(c, {}).get('motivo'), 'hallazgos': detalle.get(c, [])})
    completa = peso_eval == 100
    escalada = (total / peso_eval * 100) if peso_eval else None
    return {'total': round(total, 1), 'peso_evaluado': peso_eval, 'completa': completa,
            'total_sobre_evaluado': round(escalada, 1) if escalada is not None else None,
            'objetivo': OBJETIVO, 'cumple': completa and total >= OBJETIVO, 'criterios': filas,
            'evaluador': (evaluacion or {}).get('evaluador')}


def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Puntuación del entregable (rúbrica de Canaletto)')
    ap.add_argument('--lint', help='JSON de lint_pptx.py --json')
    ap.add_argument('--evaluacion', help='JSON con las notas subjetivas de quien miró el render')
    ap.add_argument('--perfil')
    ap.add_argument('--json')
    a = ap.parse_args()
    lint = json.load(open(a.lint, encoding='utf-8')) if a.lint else None
    ev = json.load(open(a.evaluacion, encoding='utf-8')) if a.evaluacion else None
    perfil = None
    if a.perfil:
        from marca import cargar
        perfil = cargar(a.perfil)
    r = puntuar(lint, ev, perfil)
    for f in r['criterios']:
        nota = '%4.1f' % f['nota'] if f['nota'] is not None else ' —  '
        print('  %-24s %3d%%  %s  %s' % (f['nombre'], f['peso'], nota, '+'.join(f['fuentes']) or 'sin evaluar'))
    if r['completa']:
        print('Total: %.1f / 100 (objetivo %d): %s' % (r['total'], OBJETIVO, 'cumple' if r['cumple'] else 'NO cumple'))
    else:
        print('Total parcial: %.1f de %d puntos evaluados (%.1f sobre 100 en lo evaluado). Falta evaluar: %s.'
              % (r['total'], r['peso_evaluado'], r['total_sobre_evaluado'] or 0,
                 ', '.join(f['nombre'] for f in r['criterios'] if f['nota'] is None)))
        print('No se puede afirmar que cumple el objetivo de %d sin la evaluación que falta.' % OBJETIVO)
    if a.json:
        json.dump(r, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
