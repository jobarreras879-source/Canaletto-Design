# -*- coding: utf-8 -*-
"""Calcula todas las metricas del mes a partir de los exportes de TalentLMS.

Metodologia (la de los reportes de agosto/2026, la mas cuidada hasta ahora):
  * Finalizaciones del mes = inscripciones con "Fecha de finalización" dentro del mes.
    El mes anterior se RECALCULA con la misma fuente y el mismo criterio, para que el
    comparativo sea manzanas con manzanas.
  * En progreso / No iniciados = estado actual de la inscripcion (foto al cierre, no
    exclusivo del mes). No existe dato del mes anterior para esto.
  * Horas = suma de la columna Hora de las finalizaciones fechadas del mes. Las horas de
    cursos a medias no se pueden fechar; se informan aparte y quedan fuera.
  * Usuarios que ingresaron = correos distintos con evento de inicio de sesion en la linea
    de tiempo del mes. Usuarios nuevos = numero de eventos "Registro" (el correo de esa
    fila es el del admin que dio de alta, por eso NO se deduplica por correo).
  * Usuarios registrados = "Usuarios activos" de la hoja "Visión general" del informe
    general. La hoja "Usuarios" trae el padron historico con bajas: no sirve para esto.
"""
import datetime
import os
import re
from collections import Counter, defaultdict

from . import entradas as E
from .util import clave, norm, en_mes, mes_anterior, mes_titulo, variacion


RX_CODIGO = re.compile(r'\s*\(([A-Z0-9][A-Za-z0-9._-]{1,11})\)\s*$')
# Finalizacion forzada por un admin: "El progreso del usuario X en el curso Y ha sido completado por Super Admin"
RX_MARCADO = re.compile(r'^(El progreso del usuario .* ha sido completado por |The progress of user .* (has been|was) '
                        r'(marked as )?completed by )', re.I)


def clase_estado(e):
    """'comp' | 'prog' | 'noini' segun el estado actual de la inscripcion."""
    if isinstance(e, (int, float)):               # avance en fraccion (0.5 = 50%)
        return 'noini' if float(e) == 0 else 'prog'
    s = clave(e)
    if s in ('completado', 'completed', 'aprobado', 'passed'):
        return 'comp'
    if s in ('', '-', 'none', 'no empezado', 'no iniciado', 'not started', 'not attempted'):
        return 'noini'
    if s in ('no aprobado', 'not passed', 'failed', 'en curso', 'en progreso', 'in progress'):
        return 'prog'
    if s.startswith('caducado') or s.startswith('expired'):
        # Va antes que el caso '%': 'Caducado - 100%' vencio sin finalizar -> en progreso.
        m = re.search(r'(\d+(?:\.\d+)?)%', s)
        if m:
            return 'noini' if float(m.group(1)) == 0 else 'prog'
        return 'noini'          # 'Caducado' a secas: nunca se abrio
    if s.endswith('%'):
        try:
            n = float(s.rstrip('%').split()[-1])
        except ValueError:
            return 'noini'
        return 'noini' if n == 0 else ('comp' if n >= 100 else 'prog')
    return 'noini'


def _usuarios_al_100(ins):
    total, comp = Counter(), Counter()
    for i in ins:
        total[i['mail']] += 1
        if i['clase'] == 'comp':
            comp[i['mail']] += 1
    return sum(1 for m, n in total.items() if n and comp[m] == n)


def _mediana(v):
    v = sorted(v)
    if not v:
        return None
    k = len(v) // 2
    return v[k] if len(v) % 2 else (v[k - 1] + v[k]) / 2.0


def _actividad(eventos):
    logins = [e for e in eventos if e['tipo'] in E.EV_LOGIN]
    mails = {e['mail'] for e in logins if e['mail']}
    # En "Registro" el correo de la fila es el del admin; el del usuario nuevo va en Objeto.
    nuevos_mails = set()
    for e in eventos:
        if e['tipo'] in E.EV_REGISTRO:
            m = re.search(r'\(([^()\s]+@[^()\s]+)\)', str(e['objeto'] or ''))
            if m:
                nuevos_mails.add(m.group(1).lower())
    return dict(
        nuevos_mails=nuevos_mails,
        nuevos_que_ingresaron=len(nuevos_mails & mails),
        activos=len(mails),
        logins=len(logins),
        nuevos=sum(1 for e in eventos if e['tipo'] in E.EV_REGISTRO),
        certificados=sum(1 for e in eventos if e['tipo'] in E.EV_CERTIFICADO),
        aprobados=sum(1 for e in eventos if e['tipo'] in E.EV_APROBADO),
        no_aprobados=sum(1 for e in eventos if e['tipo'] in E.EV_NO_APROBADO),
        mails=mails,
    )


def _pruebas(eventos):
    """Intentos de examen de la linea de tiempo: 'ha aprobado el test X (puntuación: 85%)'."""
    por, aprob, reprob, notas = defaultdict(list), 0, 0, []
    ap_por = Counter()
    reprobaron, aprobaron = set(), set()
    for e in eventos:
        ok = e['tipo'] in E.EV_APROBADO
        if not (ok or e['tipo'] in E.EV_NO_APROBADO):
            continue
        m = re.search(r'(?:puntuaci[oó]n|score)\s*:\s*([\d.,]+)\s*%', str(e['evento']), re.I)
        nota = float(m.group(1).replace(',', '.')) if m else None
        nombre = ' '.join(str(e['objeto'] or '').split()) or 'Sin nombre'
        por[nombre].append(nota)
        if nota is not None:
            notas.append(nota)
        if ok:
            aprob += 1
            ap_por[nombre] += 1
            aprobaron.add(e['mail'] or e['user'])
        else:
            reprob += 1
            reprobaron.add(e['mail'] or e['user'])
    lista = []
    for n, v in por.items():
        vals = [x for x in v if x is not None]
        lista.append([n, len(v), sum(vals) / len(vals) if vals else None, ap_por[n]])
    lista.sort(key=lambda x: (-x[1], x[0]))
    return dict(intentos=aprob + reprob, aprobados=aprob, reprobados=reprob,
                nota_global=sum(notas) / len(notas) if notas else None,
                usuarios_reprobaron=len(reprobaron),
                reprobaron_y_aprobaron=len(reprobaron & aprobaron),
                por_prueba=lista)


def _unir(archivos):
    """Une los eventos de varios exportes que pueden solaparse (p.ej. la linea de tiempo del
    mes anterior que llega hasta los primeros dias de este mes).

    La fecha solo trae minutos, asi que dos inicios de sesion de la misma persona en el
    mismo minuto son eventos DISTINTOS dentro de un archivo. Por eso no se deduplica evento
    por evento: de cada clave se toma el maximo de veces que aparece en un mismo archivo."""
    maximo, ejemplo = Counter(), {}
    for eventos in archivos:
        c = Counter()
        for e in eventos:
            k = (e['tipo'], e['user'], e['fecha'], str(e['evento']))
            c[k] += 1
            ejemplo.setdefault(k, e)
        for k, n in c.items():
            maximo[k] = max(maximo[k], n)
    out = []
    for k, n in maximo.items():
        out += [ejemplo[k]] * n
    return out


def calcular(cfg, anio, mes, carpeta, carpeta_cliente, dominios_otros=(), registrados_panel=None):
    alertas = []
    fuentes = {}
    inv = E.inventario(carpeta)
    a_ant, m_ant = mes_anterior(anio, mes)

    # ---------------- informe general (fuente principal) ----------------
    ig = None
    candidatos = []
    for path, _ in inv.get('informe_general', []):
        d = E.leer_informe_general(path)
        dom = d['dominio']
        nombre = os.path.basename(path)
        if cfg.get('dominio') and dom and dom != cfg['dominio']:
            alertas.append('DESCARTADO "%s": es del dominio "%s", no de %s ("%s").'
                           % (nombre, dom, cfg['nombre'], cfg['dominio']))
            continue
        if not cfg.get('dominio') and dom in dominios_otros:
            alertas.append('DESCARTADO "%s": su dominio "%s" pertenece a otro cliente.'
                           % (nombre, dom))
            continue
        candidatos.append(d)
    if candidatos:
        candidatos.sort(key=lambda d: (d['fecha_envio'] or datetime.datetime.min,
                                       len(d['inscripciones'])), reverse=True)
        ig = candidatos[0]
        fuentes['informe_general'] = ig['path']
        if len(candidatos) > 1:
            alertas.append('Hay %d informes generales validos; se uso el mas reciente: "%s".'
                           % (len(candidatos), os.path.basename(ig['path'])))

    if ig:
        partes = [E.leer_informe_general(p) for p, _ in inv.get('informe_parte', [])]
        if partes:
            vistos = {(i['mail'], i['curso'], i['matric']) for i in ig['inscripciones']}
            n0 = len(ig['inscripciones'])
            for parte in partes:
                for i in parte['inscripciones']:
                    k = (i['mail'], i['curso'], i['matric'])
                    if k not in vistos:
                        vistos.add(k)
                        ig['inscripciones'].append(i)
            fuentes['informe_partes'] = [p['path'] for p in partes]
            alertas.append('El informe general venia partido en %d archivos; se unieron (%d + %d inscripciones).'
                           % (len(partes) + 1, n0, len(ig['inscripciones']) - n0))

    # ---------------- reporte personalizado (notas / respaldo) ----------------
    pers = None
    lista = [E.leer_personalizado(p, info['fila_encabezado'])
             for p, info in inv.get('personalizado', [])]
    if lista:
        lista.sort(key=lambda d: (d['tiene_nota'], d['tiene_ffin'], len(d['filas'])), reverse=True)
        pers = lista[0]
        fuentes['personalizado'] = pers['path']

    # ---------------- inscripciones ----------------
    if ig:
        ins, metodo = ig['inscripciones'], 'fecha'
    elif pers:
        ins = pers['filas']
        metodo = 'fecha' if pers['tiene_ffin'] else 'estado'
        alertas.append('No hay informe general valido: se usa el reporte personalizado "%s" '
                       'como fuente de inscripciones.' % os.path.basename(pers['path']))
        if metodo == 'estado':
            alertas.append('El reporte personalizado no trae fecha de finalizacion: los '
                           'completados se cuentan por ESTADO (se asume que el reporte ya '
                           'viene filtrado al mes) y el mes anterior no se puede recalcular.')
    else:
        raise SystemExit('No encontre ni informe general ni reporte personalizado en %s' % carpeta)
    fuentes['metodo_completados'] = metodo
    for i in ins:
        i['clase'] = clase_estado(i['estado'])

    if metodo == 'fecha':
        comp = [i for i in ins if en_mes(i['ffin'], anio, mes)]
        comp_ant = [i for i in ins if en_mes(i['ffin'], a_ant, m_ant)]
    else:
        comp, comp_ant = [i for i in ins if i['clase'] == 'comp'], None

    # ---------------- lineas de tiempo ----------------
    archivos_tl = [E.leer_timeline(p) for p, _ in inv.get('timeline', [])]
    fuentes['timeline'] = [p for p, _ in inv.get('timeline', [])]
    if not archivos_tl:
        alertas.append('No hay linea de tiempo del mes: ingresos y usuarios nuevos quedan vacios.')
    carpeta_ant = E.carpeta_mes(carpeta_cliente, m_ant)
    inv_ant = E.inventario(carpeta_ant) if carpeta_ant else {}
    for p, _ in inv_ant.get('timeline', []):
        archivos_tl.append(E.leer_timeline(p))
        fuentes.setdefault('timeline_anterior', []).append(p)
    tl_todos = _unir(archivos_tl)
    tl_mes = [e for e in tl_todos if en_mes(e['fecha'], anio, mes)]
    tl_ant = [e for e in tl_todos if en_mes(e['fecha'], a_ant, m_ant)]

    # Inscripciones que un admin marco como completadas no son finalizaciones del alumno, y TalentLMS
    # les deja la fecha que quiere (Cliente A oct/2026: 643 caducadas marcadas el 2 y el 26/10 quedaron con
    # fecha de agosto o septiembre y subian septiembre de 381 a 932). Se sacan de los dos meses.
    marcadas = {(e['mail'], norm(RX_CODIGO.sub('', str(e['objeto'] or ''))))
                for e in tl_todos if e['tipo'] in E.EV_FINALIZACION and RX_MARCADO.match(str(e['evento']))}
    if marcadas and metodo == 'fecha':
        def no_marcada(i):
            return (i['mail'], norm(RX_CODIGO.sub('', i['curso']))) not in marcadas
        n_mes, n_ant = len(comp), len(comp_ant)
        comp = [i for i in comp if no_marcada(i)]
        comp_ant = [i for i in comp_ant if no_marcada(i)]
        fuentes['marcadas_por_admin'] = len(marcadas)
        alertas.append('%d inscripciones aparecen en la linea de tiempo como "completado por" un admin: no se '
                       'cuentan como finalizaciones (salen %d de %s y %d de %s).'
                       % (len(marcadas), n_mes - len(comp), mes_titulo(mes).lower(),
                          n_ant - len(comp_ant), mes_titulo(m_ant).lower()))
    act = _actividad(tl_mes)
    act_ant = _actividad(tl_ant) if tl_ant else None
    if tl_todos and not tl_mes:
        alertas.append('La linea de tiempo no tiene eventos de %s: revisa que el export sea del mes correcto.'
                       % mes_titulo(mes))

    llenado_ant = None
    if not act_ant:
        for p, _ in inv_ant.get('llenado', []):
            llenado_ant = E.leer_llenado(p)
            fuentes['llenado_anterior'] = p
            break
        if llenado_ant:
            alertas.append('Sin linea de tiempo de %s: usuarios activos/nuevos del mes anterior se '
                           'toman del Excel llenado de ese mes.' % mes_titulo(m_ant))
        else:
            alertas.append('Sin datos de actividad de %s (ni linea de tiempo ni Excel llenado): '
                           'el comparativo queda sin mes anterior en esas filas.' % mes_titulo(m_ant))

    # ---------------- notas ----------------
    # El reporte personalizado a veces nombra el curso CON su codigo ("Relaciones con los
    # clientes (FSC03)") y el informe general no (lo trae en otra columna): se indexa por
    # ambos nombres. En Cliente B agosto, sin esto se perdian ~435 notas.
    score = {}
    if pers and pers['tiene_nota']:
        for r in pers['filas']:
            if r['nota'] is not None:
                for k in {norm(r['curso']), norm(RX_CODIGO.sub('', r['curso']))}:
                    score[(r['mail'], k)] = r['nota']

    def nota_de(i):
        claves = [(i['mail'], norm(i['curso']))]
        if i.get('cod'):
            claves.append((i['mail'], norm('%s (%s)' % (i['curso'], i['cod']))))
        for k in claves:
            if k in score:
                return score[k]
        return None

    def notas_de(lista_comp):
        d = defaultdict(list)
        for i in lista_comp or []:
            n = nota_de(i)
            if n is not None:
                d[i['curso']].append(n)
        return {c: (sum(v) / len(v), len(v)) for c, v in d.items()}
    notas_act, notas_ant = notas_de(comp), notas_de(comp_ant)

    # ---------------- agregados ----------------
    cursos = defaultdict(lambda: {'comp': 0, 'prog': 0, 'noini': 0, 'horas': 0.0, 'usu': set()})
    for i in ins:
        if i['clase'] == 'prog':
            cursos[i['curso']]['prog'] += 1
        elif i['clase'] == 'noini':
            cursos[i['curso']]['noini'] += 1
    for i in comp:
        c = cursos[i['curso']]
        c['comp'] += 1
        c['horas'] += i['horas']
        c['usu'].add(i['mail'])
    cursos_ord = sorted(cursos.items(), key=lambda x: (-x[1]['comp'], -x[1]['prog'], x[0]))

    vision = ig['vision'] if ig else {}
    registrados = (vision.get('Actividad formativa') or {}).get('Usuarios activos')
    if registrados_panel is not None:
        if registrados is not None and registrados != registrados_panel:
            alertas.append('Usuarios registrados: se usa el dato del panel (%d) en lugar del de Vision general '
                           '(%d).' % (registrados_panel, registrados))
        registrados = registrados_panel
    if registrados is None:
        alertas.append('Sin "Usuarios activos" de Visión general: C4 (usuarios registrados) queda '
                       'en blanco y hay que llenarlo a mano desde el panel de TalentLMS.')
    horas = sum(i['horas'] for i in comp)
    horas_ant = sum(i['horas'] for i in comp_ant) if comp_ant is not None else None
    largas = sorted((i for i in comp if i['horas'] > 8), key=lambda i: -i['horas'])
    if largas:
        alertas.append('%d finalizaciones del mes registran mas de 8 h en un solo curso (la mayor: '
                       '%.1f h de %s en "%s"). Suele ser una sesion que quedo abierta; se cuentan '
                       'igual, pero conviene mencionarlo si el cliente pregunta por las horas.'
                       % (len(largas), largas[0]['horas'], largas[0]['user'], largas[0]['curso']))
    adopcion = act['activos'] / registrados if registrados else None
    if adopcion and adopcion > 1:
        alertas.append('ADOPCION > 100%% (%d ingresaron / %d registrados): probable recambio de '
                       'cohorte a mitad de mes. No forzar el numero: medir la adopcion sobre la '
                       'cohorte nueva y explicar el recambio en la nota (ver reglas). Cohorte nueva: '
                       '%d de %d usuarios nuevos ya ingresaron.'
                       % (act['activos'], registrados, act['nuevos_que_ingresaron'], len(act['nuevos_mails'])))

    nombre_por_mail = {}
    top_u = Counter()
    horas_u = Counter()
    for i in comp:
        top_u[i['mail']] += 1
        horas_u[i['mail']] += i['horas']
        nombre_por_mail.setdefault(i['mail'], i['user'] or i['mail'])
    usuarios_fin = len(top_u)

    actual = dict(
        registrados=registrados,
        padron_historico=ig['padron_historico'] if ig else None,
        activos=act['activos'], logins=act['logins'], nuevos=act['nuevos'],
        certificados=act['certificados'], aprobados=act['aprobados'],
        no_aprobados=act['no_aprobados'],
        completados=len(comp), usuarios_que_finalizaron=usuarios_fin,
        cursos_con_finalizacion=len({i['curso'] for i in comp}),
        en_progreso=sum(v['prog'] for v in cursos.values()),
        no_iniciados=sum(v['noini'] for v in cursos.values()),
        caducados=sum(1 for i in ins if clave(i['estado']).startswith('caducado')),
        inscripciones=len(ins),
        horas=horas,
        horas_a_medias=sum(i['horas'] for i in ins if i['clase'] == 'prog'),
        prom_horas_sesion=horas / act['logins'] if act['logins'] else None,
        prom_horas_usuario=horas / act['activos'] if act['activos'] else None,
        adopcion=adopcion,
        activos_que_finalizaron=len(act['mails'] & set(top_u)),
        nuevos_identificados=len(act['nuevos_mails']),
        inscripciones_completadas=sum(1 for i in ins if i['clase'] == 'comp'),
        usuarios_con_matricula=len({i['mail'] for i in ins}),
        usuarios_al_100=_usuarios_al_100(ins),
        mediana_horas_finalizacion=_mediana([i['horas'] for i in comp if i['horas'] > 0]),
        nuevos_que_ingresaron=act['nuevos_que_ingresaron'],
        adopcion_cohorte=(act['nuevos_que_ingresaron'] / float(len(act['nuevos_mails']))
                          if act['nuevos_mails'] else None),
        vision_30d=vision.get('Actividad de los últimos 30 días', {}),
    )

    anterior = dict(activos=None, logins=None, nuevos=None, completados=None, horas=None,
                    prom_horas_usuario=None, cursos_con_finalizacion=None, fuente_actividad=None)
    if act_ant:
        anterior.update(activos=act_ant['activos'], logins=act_ant['logins'],
                        nuevos=act_ant['nuevos'], fuente_actividad='linea de tiempo')
    elif llenado_ant:
        anterior.update(activos=llenado_ant['activos'], nuevos=llenado_ant['nuevos'],
                        fuente_actividad='Excel llenado del mes anterior')
    if comp_ant is not None:
        anterior.update(completados=len(comp_ant), horas=horas_ant,
                        cursos_con_finalizacion=len({i['curso'] for i in comp_ant}))
    elif llenado_ant:
        anterior.update(completados=llenado_ant['completados'], horas=llenado_ant['horas'])
    if anterior['horas'] is not None and anterior['activos']:
        anterior['prom_horas_usuario'] = anterior['horas'] / anterior['activos']

    notas = []
    for c in sorted(set(notas_act) | set(notas_ant),
                    key=lambda c: (-notas_act.get(c, (0, 0))[1], -notas_ant.get(c, (0, 0))[1], c)):
        a, p = notas_act.get(c), notas_ant.get(c)
        notas.append(dict(curso=c, actual=a[0] if a else None, n_actual=a[1] if a else 0,
                          anterior=p[0] if p else None, n_anterior=p[1] if p else 0))
    if not score and not any(e['tipo'] in E.EV_APROBADO | E.EV_NO_APROBADO for e in tl_mes):
        alertas.append('No hay notas: ni columna Average score en los reportes ni examenes en la '
                       'linea de tiempo. S6 queda sin datos.')
    elif not score:
        alertas.append('Sin "Average score" en los reportes: S6 se llena con los examenes de la '
                       'linea de tiempo (nota por examen, no por curso).')
    elif not notas_act:
        alertas.append('Hay notas en el reporte personalizado pero ninguna cruza con las '
                       'finalizaciones del mes (cursos sin examen o el reporte no cubre el mes).')

    pruebas = _pruebas(tl_mes)
    pruebas_ant = _pruebas(tl_ant) if tl_ant else None
    return dict(
        pruebas=pruebas, pruebas_ant=pruebas_ant,
        cliente=cfg['id'], nombre=cfg['nombre'], licencia=cfg.get('licencia', ''),
        anio=anio, mes=mes, mes_nombre=mes_titulo(mes), anio_ant=a_ant, mes_ant=m_ant,
        mes_ant_nombre=mes_titulo(m_ant),
        carpeta=carpeta, fuentes=fuentes, alertas=alertas,
        actual=actual, anterior=anterior,
        variaciones={k: variacion(actual.get(k), anterior.get(k))
                     for k in ('activos', 'nuevos', 'completados', 'horas', 'prom_horas_usuario')},
        cursos=[dict(curso=k, comp=v['comp'], prog=v['prog'], noini=v['noini'],
                     horas=v['horas'], usuarios=len(v['usu'])) for k, v in cursos_ord],
        top_usuarios=[[nombre_por_mail[m], n] for m, n in top_u.most_common(10)],
        top_usuarios_horas=[[nombre_por_mail[m], h, top_u[m]] for m, h in horas_u.most_common(10)],
        # mismo orden que 'cursos' (empates: mas en progreso, luego nombre); most_common desempataba
        # por orden de lectura y el top de la diap. 2 de Cliente B no coincidia con el de la 3 (oct/2026)
        top_cursos=[[k, v['comp']] for k, v in cursos_ord if v['comp']][:10],
        horas_curso=sorted(([k, v['horas'], len(v['usu'])] for k, v in cursos.items() if v['horas'] > 0),
                           key=lambda x: -x[1]),
        notas=notas,
        notas_cobertura=dict(actual=sum(n['n_actual'] for n in notas), completados=len(comp),
                             anterior=sum(n['n_anterior'] for n in notas),
                             completados_ant=len(comp_ant) if comp_ant is not None else None),
        detalle=[[i['user'], i['mail'], i['curso'],
                  i['ffin'].strftime('%d/%m/%Y %H:%M') if i['ffin'] else '',
                  round(i['horas'], 2), nota_de(i)]
                 for i in sorted(comp, key=lambda x: (x['ffin'] or datetime.datetime.min, x['user']))],
    )
