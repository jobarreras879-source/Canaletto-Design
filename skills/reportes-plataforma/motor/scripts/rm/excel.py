# -*- coding: utf-8 -*-
"""Llena la plantilla de Excel (Resumen + S1..S7 + hoja de detalle) con los datos del mes."""
import openpyxl
import openpyxl.styles
from openpyxl.utils import get_column_letter

from .util import mes_nombre, nombre_hoja

SIN_DATO = '—'   # texto (no vacio); en S5 las filas sin dato llevan "—" tambien en D:F, no formula
MIN_COMPARATIVO = 5   # S6: con menos notas en alguno de los dos meses no se dice "Mejoró"/"Bajó"


def _copiar_estilo(ws, fila_origen, filas_destino, ncols):
    for r in filas_destino:
        for col in range(1, ncols + 1):
            src, dst = ws.cell(row=fila_origen, column=col), ws.cell(row=r, column=col)
            dst.font = src.font.copy()
            dst.border = src.border.copy()
            dst.fill = src.fill.copy()
            dst.alignment = src.alignment.copy()
            dst.number_format = src.number_format


def _tabla_con_total(ws, fila_ini, fila_total, merge_total, n_filas, ncols, etiqueta_total):
    """Deja espacio para n_filas antes de la fila de totales (insertando filas si hace falta).

    Hay que desmergear el total ANTES de insertar: openpyxl no mueve los rangos combinados
    y la fila de totales se pierde al guardar."""
    capacidad = fila_total - fila_ini
    if merge_total in [str(m) for m in ws.merged_cells.ranges]:
        ws.unmerge_cells(merge_total)
    if n_filas > capacidad:
        extra = n_filas - capacidad
        ws.insert_rows(fila_total, amount=extra)
        _copiar_estilo(ws, fila_total - 1, range(fila_total, fila_total + extra), ncols)
        fila_total += extra
    for r in range(fila_ini, fila_total):
        for col in range(1, ncols + 1):
            ws.cell(row=r, column=col).value = None
    ws.merge_cells('A%d:B%d' % (fila_total, fila_total))
    ws.cell(row=fila_total, column=1).value = etiqueta_total
    return fila_total


def _hoja(wb, prefijo):
    for n in wb.sheetnames:
        if n.startswith(prefijo):
            return wb[n]
    raise KeyError('La plantilla no tiene hoja "%s..."' % prefijo)


def validar_hallazgos(filas):
    """S7: maximo 2 ITEMS contando hallazgos y recomendaciones juntos (ver reglas)."""
    n = sum(1 for f in filas for k in ('hallazgo', 'recomendacion') if (f.get(k) or '').strip())
    if n > 2:
        raise SystemExit('S7 admite maximo 2 items entre hallazgos y recomendaciones (hay %d). '
                         'Deja solo los de mayor impacto; el resto se descarta.' % n)
    if n == 0:
        raise SystemExit('hallazgos.json no tiene ningun hallazgo ni recomendacion.')
    return n


def llenar(plantilla, salida, d, hallazgos=None):
    A, P = d['actual'], d['anterior']
    mes, mes_ant = d['mes_nombre'], d['mes_ant_nombre']
    wb = openpyxl.load_workbook(plantilla)

    # ------------------------------------------------ Resumen
    res = _hoja(wb, '📊') if any(n.startswith('📊') for n in wb.sheetnames) else None
    if res is None:
        res = next((wb[n] for n in wb.sheetnames if 'Resumen' in n), None)
    if res is not None:
        res['B2'], res['D2'], res['F2'] = d['nombre'], '%s %d' % (mes, d['anio']), d['licencia']

    # ------------------------------------------------ S1
    ws = _hoja(wb, 'S1 - ')
    ws['A2'] = ('Fuente: hoja "Visión general" del informe general (usuarios activos) y línea de '
                'tiempo de %s (ingresos y altas).' % mes.lower())
    if A['registrados'] is not None:
        ws['C4'] = A['registrados']
        ws['D4'] = ('Usuarios activos hoy según "Visión general" del informe general.'
                    + (' La hoja "Usuarios" trae %d filas porque incluye dados de baja.'
                       % A['padron_historico'] if A['padron_historico'] else ''))
    else:
        ws['C4'] = None
        ws['D4'] = ('LLENAR A MANO: TalentLMS → Reports → User Reports, sin filtro de fecha '
                    '(no hubo informe general este mes).')
    ws['C5'] = A['activos']
    ws['D5'] = 'Línea de tiempo de %s: %d inicios de sesión de %d usuarios distintos' % (
        mes.lower(), A['logins'], A['activos'])
    if A['adopcion'] is not None and A['adopcion'] > 1:
        # Recambio de cohorte: la adopcion activos/registrados pasa de 100% y no significa nada.
        if A['adopcion_cohorte'] is not None:
            ws['C7'] = round(A['adopcion_cohorte'], 4)
            ws['D7'] = ('Recambio de cohorte en el mes: %d ingresaron sobre %d registrados hoy (%.0f%%), '
                        'así que se mide la adopción sobre la cohorte nueva: %d de %d usuarios nuevos '
                        'ya ingresaron.' % (A['activos'], A['registrados'], A['adopcion'] * 100,
                                            A['nuevos_que_ingresaron'], A['nuevos_identificados']))
        else:
            ws['C7'] = SIN_DATO
            ws['D7'] = ('Recambio de cohorte: %d ingresaron sobre %d registrados hoy. La tasa no se '
                        'fuerza; ver nota del reporte.' % (A['activos'], A['registrados']))
    ws['C6'] = A['nuevos']
    ws['D6'] = ('Eventos "Registro" de la línea de tiempo. Cada evento es un usuario nuevo: el '
                'correo de la fila es el del admin que lo dio de alta.')

    # ------------------------------------------------ S2
    ws = _hoja(wb, 'S2 - ')
    ws['A2'] = ('Fuente: %s. Completados = finalizaciones con fecha de %s/%d. En Progreso / No '
                'Iniciados = estado de la inscripción al cierre del export (no exclusivo del mes).'
                % ('informe general "Progreso de formación" (%d inscripciones)' % A['inscripciones']
                   if d['fuentes'].get('informe_general') else 'reporte personalizado',
                   mes.lower(), d['anio']))
    cursos = d['cursos']
    ft = _tabla_con_total(ws, 4, 14, 'A14:B14', len(cursos), 5, 'TOTALES')
    for n, c in enumerate(cursos, start=1):
        r = 3 + n
        ws.cell(row=r, column=1).value = n
        ws.cell(row=r, column=2).value = c['curso']
        ws.cell(row=r, column=3).value = c['comp']
        ws.cell(row=r, column=4).value = c['prog']
        ws.cell(row=r, column=5).value = c['noini']
    ult = 3 + max(len(cursos), 1)
    for col in 'CDE':
        ws['%s%d' % (col, ft)] = '=SUM(%s4:%s%d)' % (col, col, ult)
    if res is not None:
        res['C8'] = "='%s'!C%d" % (ws.title, ft)
        res['C9'] = "='%s'!D%d" % (ws.title, ft)

    # ------------------------------------------------ S3
    ws = _hoja(wb, 'S3 - ')
    for i in range(10):
        for col in (2, 3, 6, 7):
            ws.cell(row=5 + i, column=col).value = None
    for i, (nombre, c) in enumerate(d['top_usuarios'], start=5):
        ws.cell(row=i, column=2).value = nombre
        ws.cell(row=i, column=3).value = c
    for i, (curso, c) in enumerate(d['top_cursos'], start=5):
        ws.cell(row=i, column=6).value = curso
        ws.cell(row=i, column=7).value = c

    # ------------------------------------------------ S4
    ws = _hoja(wb, 'S4 - ')
    ws['A2'] = ("Fuente: columna 'Hora' sumada sobre las %d finalizaciones fechadas en %s. Las %d "
                "inscripciones a medias acumulan %.2f h que TalentLMS no fecha: quedan fuera para "
                "poder comparar entre meses." % (A['completados'], mes.lower(), A['en_progreso'],
                                                  A['horas_a_medias']))
    ws['C4'] = round(A['horas'], 2)
    ws['D4'] = 'Suma de la columna Hora de las %d finalizaciones fechadas en %s' % (
        A['completados'], mes.lower())
    ws['C5'] = A['activos']
    ws['D5'] = 'Usuarios distintos con inicio de sesión en el mes (%d de ellos completaron algún curso)' % (
        A['activos_que_finalizaron'])
    ws['C6'] = round(A['prom_horas_sesion'], 2) if A['prom_horas_sesion'] is not None else SIN_DATO
    ws['D6'] = '%.2f h / %d inicios de sesión' % (A['horas'], A['logins'])
    # La plantilla trae el encabezado del detalle perdido en la fila 1010: se sube a la fila 10.
    if ws['A1010'].value == '#':
        for col in range(1, 5):
            src, dst = ws.cell(row=1010, column=col), ws.cell(row=10, column=col)
            dst.value = src.value
            dst.font, dst.fill = src.font.copy(), src.fill.copy()
            dst.border, dst.alignment = src.border.copy(), src.alignment.copy()
            src.value = None
    ws['D10'] = 'Usuarios que finalizaron'   # la plantilla dice "Usuarios Activos", pero cuenta finalizaciones
    det = d['horas_curso']
    ft = _tabla_con_total(ws, 11, 21, 'A21:B21', len(det), 4, 'TOTAL')
    for i, (curso, h, u) in enumerate(det, start=1):
        r = 10 + i
        ws.cell(row=r, column=1).value = i
        ws.cell(row=r, column=2).value = curso
        ws.cell(row=r, column=3).value = round(h, 2)
        ws.cell(row=r, column=4).value = u
    ult = 10 + max(len(det), 1)
    ws.cell(row=ft, column=3).value = '=SUM(C11:C%d)' % ult
    ws.cell(row=ft, column=4).value = '=SUM(D11:D%d)' % ult
    for r in range(ft + 1, ws.max_row + 1):
        for col in range(1, 5):
            ws.cell(row=r, column=col).value = None

    # ------------------------------------------------ S5
    ws = _hoja(wb, 'S5 - ')
    ws['B3'], ws['C3'] = 'Mes Anterior (%s)' % mes_ant, 'Mes Actual (%s)' % mes

    def v(x, dec=None):
        if x is None:
            return SIN_DATO
        return round(x, dec) if dec is not None else x
    filas = [(4, P['activos'], A['activos'], None), (5, P['nuevos'], A['nuevos'], None),
             (6, P['horas'], A['horas'], 2), (7, P['prom_horas_usuario'], A['prom_horas_usuario'], 2),
             (8, P['completados'], A['completados'], None), (9, None, A['en_progreso'], None)]
    for r, b, c, dec in filas:
        ws['B%d' % r], ws['C%d' % r] = v(b, dec), v(c, dec)
        if b is None or c is None:
            # Excel trata el texto como mayor que cualquier numero: "—" vs 211 daria "▼ Bajó"
            for col in 'DEF':
                ws['%s%d' % (col, r)] = SIN_DATO
    notas = ['%s está recalculado con la misma fuente y el mismo criterio que %s (fechas de '
             'finalización y línea de tiempo del mes), no copiado del reporte anterior.'
             % (mes_ant, mes.lower())]
    if P.get('fuente_actividad') and P['fuente_actividad'] != 'linea de tiempo':
        notas.append('Activos y nuevos de %s vienen del %s.' % (mes_ant.lower(), P['fuente_actividad']))
    if (d.get('fuentes') or {}).get('marcadas_por_admin'):
        notas.append('Ninguno de los dos meses cuenta las %d inscripciones que un admin marcó como completadas '
                     '(línea de tiempo): no son finalizaciones de los alumnos.' % d['fuentes']['marcadas_por_admin'])
    notas.append('"Cursos en progreso" no tiene dato del mes anterior: es una foto del estado '
                 'actual y no se puede reconstruir hacia atrás.')
    ws['A11'] = ' '.join(notas)

    # ------------------------------------------------ S6
    ws = _hoja(wb, 'S6 - ')
    ws['B4'], ws['C4'] = 'Nota Prom. %s' % mes_ant, 'Nota Prom. %s' % mes
    notas_c = d['notas'][:max(10, len(d['notas']))]
    ultima = 14
    if len(notas_c) > 10:
        _copiar_estilo(ws, 14, range(15, 5 + len(notas_c)), 6)
        ultima = 4 + len(notas_c)
    for r in range(5, ultima + 1):            # sin filas "fantasma" que digan "→ Igual"
        for col in range(1, 7):
            ws.cell(row=r, column=col).value = None
    cob = d['notas_cobertura']
    pr, pr_ant = d.get('pruebas') or {}, d.get('pruebas_ant') or {}
    if not notas_c and pr.get('intentos'):
        ant_por = {x[0]: x[2] for x in (pr_ant.get('por_prueba') or [])}
        filas = pr['por_prueba']
        if len(filas) > 10:
            _copiar_estilo(ws, 14, range(15, 5 + len(filas)), 6)
            for r in range(15, 5 + len(filas)):
                for col in range(1, 7):
                    ws.cell(row=r, column=col).value = None
        ws['A3'] = ('Notas de los exámenes rendidos en %s (línea de tiempo): %d intentos, %d aprobados y '
                    '%d reprobados, promedio global %.1f%%.' % (mes.lower(), pr['intentos'], pr['aprobados'],
                                                              pr['reprobados'], pr['nota_global'] or 0))
        for r, (nombre, n, prom, _ap) in enumerate(filas, start=5):
            p = ant_por.get(nombre)
            ws.cell(row=r, column=1).value = nombre
            ws.cell(row=r, column=2).value = round(p, 2) if p is not None else SIN_DATO
            ws.cell(row=r, column=3).value = round(prom, 2) if prom is not None else SIN_DATO
            if prom is not None and p is not None:
                dif = prom - p
                ws.cell(row=r, column=4).value = round(dif, 2)
                ws.cell(row=r, column=5).value = ('✅ Mejoró' if dif > 0.05 else
                                                  '❌ Bajó' if dif < -0.05 else '→ Igual')
            else:
                ws.cell(row=r, column=4).value = SIN_DATO
                ws.cell(row=r, column=5).value = 'Sin mes anterior' if p is None else SIN_DATO
            ws.cell(row=r, column=6).value = '%d intentos en %s' % (n, mes.lower())
    elif not notas_c:
        ws['A3'] = 'Sin notas registradas en las finalizaciones de %s.' % mes.lower()
        ws['A5'] = 'Sin datos comparativos este mes'
    else:
        ws['A3'] = ('Notas por curso: "Average score" del reporte personalizado cruzado con las '
                    'finalizaciones fechadas de cada mes. Cubre %d de %d finalizaciones de %s%s.'
                    % (cob['actual'], cob['completados'], mes.lower(),
                       '' if cob['completados_ant'] is None else
                       ' y %d de %d de %s' % (cob['anterior'], cob['completados_ant'], mes_ant.lower())))
        for r, n in enumerate(notas_c, start=5):
            a, p = n['actual'], n['anterior']
            ws.cell(row=r, column=1).value = n['curso']
            ws.cell(row=r, column=2).value = round(p, 2) if p is not None else SIN_DATO
            ws.cell(row=r, column=3).value = round(a, 2) if a is not None else SIN_DATO
            if a is not None and p is not None:
                dif = a - p
                ws.cell(row=r, column=4).value = round(dif, 2)
                if min(n['n_actual'] or 0, n['n_anterior'] or 0) < MIN_COMPARATIVO:
                    ws.cell(row=r, column=5).value = 'Sin comparativo'   # pocas notas: la diferencia es ruido
                else:
                    ws.cell(row=r, column=5).value = ('✅ Mejoró' if dif > 0.05 else
                                                      '❌ Bajó' if dif < -0.05 else '→ Igual')
            else:
                ws.cell(row=r, column=4).value = SIN_DATO
                ws.cell(row=r, column=5).value = 'Sin mes anterior' if p is None else SIN_DATO
            obs = []
            if n['n_actual']:
                obs.append('%d en %s' % (n['n_actual'], mes.lower()))
            if n['n_anterior']:
                obs.append('%d en %s' % (n['n_anterior'], mes_ant.lower()))
            ws.cell(row=r, column=6).value = ' / '.join(obs)

    # ------------------------------------------------ S7
    ws = _hoja(wb, 'S7 - ')
    for r in range(4, 12):
        for col in range(1, 6):
            ws.cell(row=r, column=col).value = None
    if hallazgos:
        filas = hallazgos['filas']
        validar_hallazgos(filas)
        for i, f in enumerate(filas, start=4):
            ws.cell(row=i, column=1).value = i - 3
            ws.cell(row=i, column=2).value = (f.get('hallazgo') or '').strip() or None
            ws.cell(row=i, column=3).value = (f.get('recomendacion') or '').strip() or None
            ws.cell(row=i, column=4).value = f.get('prioridad', 'Alta')
            ws.cell(row=i, column=5).value = f.get('estado', 'Abierto')

    # ------------------------------------------------ Detalle de finalizaciones
    nombre_det = nombre_hoja('Detalle Finalizaciones', mes)
    if nombre_det in wb.sheetnames:
        del wb[nombre_det]
    det = wb.create_sheet(nombre_det)
    det.append(['#', 'Usuario', 'Correo', 'Curso', 'Fecha de finalización', 'Horas', 'Nota'])
    for c in det[1]:
        c.font = openpyxl.styles.Font(bold=True, color='FFFFFF')
        c.fill = openpyxl.styles.PatternFill('solid', fgColor='2F5597')
    for n, fila in enumerate(d['detalle'], start=1):
        det.append([n] + list(fila))
    for i, w in enumerate((5, 34, 30, 55, 20, 9, 8), start=1):
        det.column_dimensions[get_column_letter(i)].width = w
    det.freeze_panes = 'A2'

    wb.save(salida)
    return salida
