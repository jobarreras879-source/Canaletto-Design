# -*- coding: utf-8 -*-
"""Resumen de la plataforma y patrones de uso para un reporte de crecimiento (formato Cliente E, sept/2026).

    python patrones_uso.py --informe "<proyecto>\\Cliente E\\Septiembre\\Reporte General.xlsx" \\
        --timelines "<proyecto>\\Cliente E\\junio\\Linea de tiempo Cliente E junio.csv" ... "Septiembre\\Linea de tiempo.csv" \\
        --salida "<proyecto>\\Cliente E\\Septiembre\\datos_patrones.json"

Solo cuenta alumnos: excluye a quien no sea de tipo alumno en la hoja Usuarios (Learner-Type, Estudiante...)
y los nombres de --excluir (por defecto la cuenta "Soporte la empresa").
Las lineas de tiempo pueden venir en ingles o en espanol; se normalizan.
Las horas son las que exporta TalentLMS: la zona horaria del portal (preguntar al usuario cual es).

Saca:
  foto de la plataforma (Reporte General): usuarios activos, alumnos del padron, nunca entraron, sin ningun
    curso completado, al 100%, inscripciones por estado, avance por curso, segmentos (pais, area...), niveles,
    paquete de cursos mas repetido (efecto del grupo predeterminado);
  patrones (lineas de tiempo): alumnos activos / ingresos / finalizaciones por mes, constancia (meses y dias
    distintos por alumno), ingresos por dia de la semana y por franja horaria, evaluaciones, lo que crearon los
    administradores en el ultimo mes (cursos, rutas, uso de IA).
"""
import argparse
import json
import os
import statistics
import sys
from collections import Counter, defaultdict

import openpyxl

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor', 'scripts'))
from rm import entradas as E  # noqa: E402

INGLES = {'login': 'iniciar sesion', 'completion': 'finalizacion', 'add': 'anadir', 'badge': 'insignia',
          'certificate': 'certificado', 'passed': 'aprobado', 'not passed': 'no aprobado',
          'registration': 'registro', 'level': 'nivel', 'ai': 'ia', 'create': 'crear', 'update': 'actualizar',
          'remove': 'eliminar', 'delete': 'eliminar', 'reset': 'restablecer'}
TIPOS_ALUMNO = ('learner', 'estudiante', 'alumno', 'aprendiz')
SEGMENTOS = ('País', 'Pais', 'Departamento', 'Área', 'Area', 'OU', 'Sucursal', 'Género', 'Genero', 'División')
DIAS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
FRANJAS = [('Madrugada (0-6 h)', range(0, 7)), ('Mañana (7-12 h)', range(7, 13)), ('Tarde (13-17 h)', range(13, 18)),
           ('Noche temprana (18-20 h)', range(18, 21)), ('Noche (21-23 h)', range(21, 24))]
NOMBRES_MES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre',
               'Noviembre', 'Diciembre']


def nombre_usuario(u):
    if u.get('User'):
        return ' '.join(str(u['User']).split())
    return ' '.join(('%s %s' % (u.get('Nombre') or '', u.get('Apellido(s)') or '')).split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--informe', required=True)
    ap.add_argument('--timelines', nargs='+', required=True)
    ap.add_argument('--salida', required=True)
    ap.add_argument('--excluir', nargs='*', default=['Soporte la empresa'])
    a = ap.parse_args()

    ig = E.leer_informe_general(a.informe)
    vision = ig['vision']
    wb = openpyxl.load_workbook(a.informe, read_only=True, data_only=True)
    filas = list(wb['Usuarios'].iter_rows(values_only=True))
    cab = list(filas[0])
    usuarios = [dict(zip(cab, r)) for r in filas[1:] if r and r[0]]
    n_catalogo = (sum(1 for r in list(wb['Cursos'].iter_rows(values_only=True))[1:] if r and r[0])
                  if 'Cursos' in wb.sheetnames else None)
    prog = list(wb['Progreso de formación'].iter_rows(values_only=True)) if 'Progreso de formación' in wb.sheetnames else []
    wb.close()

    es_alumno = lambda u: str(u.get('Tipo de usuario') or '').lower().startswith(TIPOS_ALUMNO)  # noqa: E731
    staff = {nombre_usuario(u) for u in usuarios if not es_alumno(u)} | set(a.excluir)
    alumnos = [u for u in usuarios if es_alumno(u)]
    entro = lambda u: hasattr(u.get('Último inicio de sesión'), 'strftime')  # noqa: E731
    asig = lambda u: u.get('Cursos asignados') or 0  # noqa: E731
    comp = lambda u: u.get('Cursos completados') or 0  # noqa: E731

    ins = [i for i in ig['inscripciones'] if i['user'] not in staff]
    estados = Counter()
    cursos = defaultdict(lambda: {'inscritos': 0, 'completados': 0, 'sin_empezar': 0, 'min': []})
    for i in ins:
        st = str(i['estado']).lower()
        c = cursos[i['curso']]
        c['inscritos'] += 1
        if isinstance(i['estado'], (int, float)):
            estados['En curso'] += 1
        elif st.startswith(('complet', 'completed')):
            estados['Completadas'] += 1
            c['completados'] += 1
            if i['horas'] > 0:
                c['min'].append(i['horas'] * 60)
        elif st.startswith(('no empezado', 'not started')):
            estados['Sin empezar'] += 1
            c['sin_empezar'] += 1
        elif st.startswith(('caducado', 'expired')):
            estados['Caducadas'] += 1
        else:
            estados['Otro'] += 1
    tabla = sorted(({'curso': k, 'inscritos': v['inscritos'], 'completados': v['completados'],
                     'sin_empezar': v['sin_empezar'], 'pct': v['completados'] / v['inscritos'],
                     'mediana_min': round(statistics.median(v['min'])) if v['min'] else None}
                    for k, v in cursos.items()), key=lambda c: -c['inscritos'])

    # paquete de cursos mas repetido (columna de correo + nombre del curso de "Progreso de formacion")
    paquetes = []
    if prog:
        h = [str(x) for x in prog[0]]
        i_mail = next((k for k, x in enumerate(h) if 'orreo' in x or 'mail' in x.lower()), None)
        i_cur = next((k for k, x in enumerate(h) if 'curso' in x.lower() or 'course' in x.lower()), None)
        if i_mail is not None and i_cur is not None:
            por = defaultdict(set)
            for r in prog[1:]:
                if r and r[i_mail]:
                    por[r[i_mail]].add(r[i_cur])
            paquetes = [{'alumnos': n, 'cursos': sorted(c)} for c, n in
                        Counter(frozenset(v) for v in por.values()).most_common(3)]

    segmentos = {}
    for campo in SEGMENTOS:
        if campo not in cab:
            continue
        g = defaultdict(lambda: {'alumnos': 0, 'nunca': 0, 'asignados': 0, 'completados': 0})
        for u in alumnos:
            x = g[str(u.get(campo) or '—').strip() or '—']
            x['alumnos'] += 1
            x['nunca'] += not entro(u)
            x['asignados'] += asig(u)
            x['completados'] += comp(u)
        segmentos[campo] = sorted(({'nombre': k, **v, 'pct': v['completados'] / v['asignados'] if v['asignados'] else 0}
                                   for k, v in g.items()), key=lambda s: -s['alumnos'])

    # lineas de tiempo
    eventos, vistos = [], set()
    for ruta in a.timelines:
        for e in E.leer_timeline(ruta):
            e['tipo'] = INGLES.get(e['tipo'], e['tipo'])
            k = (e['fecha'], e['user'], e['evento'])
            if k not in vistos:
                vistos.add(k)
                eventos.append(e)
    meses = sorted({e['fecha'].strftime('%Y-%m') for e in eventos})
    meses = [m for m in meses if sum(1 for e in eventos if e['fecha'].strftime('%Y-%m') == m) > 5]
    de_al = [e for e in eventos if e['user'] not in staff and e['fecha'].strftime('%Y-%m') in meses]
    logins = [e for e in de_al if e['tipo'] == 'iniciar sesion']
    finales = [e for e in de_al if e['tipo'] == 'finalizacion']
    por_mes = [{'mes': NOMBRES_MES[int(m[5:]) - 1], 'clave': m,
                'alumnos_activos': len({e['user'] for e in logins if e['fecha'].strftime('%Y-%m') == m}),
                'ingresos': sum(1 for e in logins if e['fecha'].strftime('%Y-%m') == m),
                'finalizaciones': sum(1 for e in finales if e['fecha'].strftime('%Y-%m') == m)} for m in meses]
    mu, du = defaultdict(set), defaultdict(set)
    for e in logins:
        mu[e['user']].add(e['fecha'].strftime('%Y-%m'))
        du[e['user']].add(e['fecha'].date())
    pd_, ph = Counter(e['fecha'].weekday() for e in logins), Counter(e['fecha'].hour for e in logins)
    ultimo = meses[-1] if meses else None
    adm = [e for e in eventos if ultimo and e['fecha'].strftime('%Y-%m') == ultimo and e['user'] in staff]
    rutas = sorted({e['evento'].split('learning path ')[1].split(' by ')[0] for e in eventos
                    if ultimo and e['fecha'].strftime('%Y-%m') == ultimo and 'to the learning path ' in e['evento']})

    datos = {
        'fecha_export': vision['Comunicar información']['Fecha de envío'].strftime('%d/%m/%Y'),
        'usuarios_activos': vision['Actividad formativa']['Usuarios activos'],
        'alumnos_padron': len(alumnos),
        'nunca_entraron': sum(1 for u in alumnos if not entro(u)),
        'sin_ningun_curso_completado': sum(1 for u in alumnos if asig(u) and not comp(u)),
        'al_100': sum(1 for u in alumnos if asig(u) and comp(u) == asig(u)),
        'inscripciones': len(ins), 'estados': dict(estados),
        'cursos_catalogo': n_catalogo, 'tabla_cursos': tabla, 'paquetes_repetidos': paquetes,
        'segmentos': segmentos,
        'niveles': dict(Counter(str(u.get('Nivel')) for u in alumnos)) if 'Nivel' in cab else {},
        'por_mes': por_mes,
        'alumnos_con_ingreso': len(mu),
        'meses_activos': dict(Counter(len(v) for v in mu.values())),
        'un_solo_dia': sum(1 for v in du.values() if len(v) == 1),
        'por_dia': [(DIAS[d], pd_.get(d, 0)) for d in range(7)],
        'por_franja': [(n, sum(ph.get(h, 0) for h in r)) for n, r in FRANJAS],
        'por_hora': [(h, ph.get(h, 0)) for h in range(24)],
        'total_ingresos': len(logins),
        'evaluaciones': dict(Counter(e['tipo'] for e in de_al if e['tipo'] in ('aprobado', 'no aprobado'))),
        'creados_ultimo_mes': sorted({str(e['objeto']) for e in adm if e['tipo'] == 'crear'}),
        'rutas_ultimo_mes': rutas,
        'eventos_ia_ultimo_mes': sum(1 for e in adm if e['tipo'] == 'ia'),
        'staff_excluido': sorted(staff),
    }
    with open(a.salida, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1, default=str)

    print('Export %s | activos %s | alumnos %d | nunca entraron %d | sin completar %d | al 100%% %d'
          % (datos['fecha_export'], datos['usuarios_activos'], len(alumnos), datos['nunca_entraron'],
             datos['sin_ningun_curso_completado'], datos['al_100']))
    print('Inscripciones', len(ins), dict(estados), '| catalogo', n_catalogo)
    print('Por mes', [(m['mes'], m['alumnos_activos'], m['ingresos'], m['finalizaciones']) for m in por_mes])
    print('Constancia: %d alumnos, meses %s, un solo dia %d' % (len(mu), datos['meses_activos'], datos['un_solo_dia']))
    print('Dias', datos['por_dia'])
    print('Franjas', datos['por_franja'])
    print('Paquete mas repetido', paquetes[:1])
    print('Segmentos', {k: [(s['nombre'], s['alumnos'], s['nunca'], round(s['pct'] * 100)) for s in v[:6]]
                        for k, v in segmentos.items()})
    print('Ultimo mes, admins crearon', datos['creados_ultimo_mes'], '| rutas', rutas)
    print('->', a.salida)


if __name__ == '__main__':
    main()
