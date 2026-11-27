# -*- coding: utf-8 -*-
"""Genera los CSV de ejemplo (todo ficticio) y los convierte en datasets normalizados con la integración CSV.

    python datos/ejemplos/generar_ejemplos.py

Tres casos inventados, uno por perfil de demostración (nucleo/tokens/):
  - aurora: ventas y operación de una empresa de logística (COP, es-CO);
  - bosque: capacitación en una institución educativa (EUR, es-ES), con un mes sin dato a propósito;
  - norte: proyectos y finanzas de una consultora (USD, en-US).
Ningún dato viene de un cliente real.
"""
import csv
import os
import random
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
KC = ['id', 'nombre', 'valor', 'anterior', 'meta', 'unidad', 'formato', 'subir_es_bueno']
SC = ['serie', 'nombre', 'tipo', 'objetivo', 'unidad', 'formato', 'x', 'y', 'y2', 'z', 'grupo']
M12 = ['nov', 'dic', 'ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct']


def escribir(nombre, cab, filas):
    with open(os.path.join(AQUI, nombre), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)


def coma(v):
    return str(v).replace('.', ',')


def main():
    r = random.Random(20261127)
    # 1 · Aurora Logística: ventas (COP, es-CO: miles con punto, decimales con coma)
    escribir('aurora_kpis.csv', KC, [
        ['ventas', 'Ventas del mes', '1.842.500.000', '1.716.300.000', '1.800.000.000', 'COP', 'moneda', 'si'],
        ['pedidos', 'Pedidos entregados', '12.480', '11.935', '', 'pedidos', 'num', 'si'],
        ['ticket', 'Ticket promedio', '147.636', '143.800', '', 'COP', 'moneda', 'si'],
        ['a_tiempo', 'Entregas a tiempo', '0,934', '0,951', '0,95', '%', 'pct', 'si'],
        ['reclamos', 'Reclamos', '212', '187', '', 'tickets', 'num', 'no']])
    ventas = [1402, 1520, 1310, 1355, 1460, 1498, 1552, 1611, 1590, 1688, 1716, 1842]
    filas = [['ventas_mes', 'Ventas por mes (millones)', 'temporal', 'tendencia', 'COP', 'num', m, v, '', '', '']
             for m, v in zip(M12, ventas)]
    reg = [('Andina', 612, 590), ('Caribe', 441, 470), ('Pacífico', 318, 300), ('Orinoquía', 156, 170), ('Amazonía', 72, 60)]
    filas += [['ventas_region', 'Ventas por región (millones)', 'categorica', 'comparacion', 'COP', 'num', n, a, '', '', '']
              for n, a, _ in reg]
    filas += [['desvio_region', 'Desviación contra presupuesto (millones)', 'categorica', 'financiero', 'COP', 'num', n, a - p, '', '', '']
              for n, a, p in reg]
    filas += [['canal', 'Ventas por canal', 'composicion', 'composicion', 'COP', 'num', c, v, '', '', '']
              for c, v in [('Corporativo', 1050), ('Pymes', 512), ('Comercio electrónico', 280)]]
    filas += [['embudo', 'Embudo comercial', 'etapas', 'flujo', 'oportunidades', 'num', e, v, '', '', '']
              for e, v in [('Prospectos', 4820), ('Contactados', 2310), ('Propuestas', 864), ('Cerrados', 402)]]
    escribir('aurora_series.csv', SC, filas)

    # 2 · Bosque Educación: capacitación (EUR, es-ES)
    escribir('bosque_kpis.csv', KC, [
        ['activos', 'Personas activas', '1.284', '1.190', '', 'personas', 'num', 'si'],
        ['completados', 'Cursos completados', '2.316', '1.988', '', 'inscripciones', 'num', 'si'],
        ['horas', 'Horas de formación', '6.842,5', '6.120', '', 'horas', 'horas', 'si'],
        ['adopcion', 'Adopción', '0,712', '0,664', '0,75', '%', 'pct', 'si'],
        ['inversion', 'Inversión del mes', '48.200', '51.000', '', 'EUR', 'moneda', 'no']])
    fin = [880, 912, 640, 1210, 1544, 1602, 1488, 1590, 1720, 1650, 1988, 2316]
    filas = [['finalizaciones', 'Finalizaciones por mes', 'temporal', 'tendencia', 'inscripciones', 'num', m, v, '', '', '']
             for m, v in zip(M12, fin)]
    filas[3][7] = ''          # febrero sin dato a propósito: se marca "s/d", no se inventa
    cursos = [('Prevención de riesgos laborales', 512), ('Igualdad y diversidad en el trabajo', 418),
              ('Protección de datos personales', 366), ('Atención al estudiante', 301), ('Ofimática avanzada', 254),
              ('Primeros auxilios', 198), ('Inglés para docentes', 141)]
    filas += [['cursos', 'Cursos con más finalizaciones', 'categorica', 'comparacion', 'inscripciones', 'num', c, v, '', '', '']
              for c, v in cursos]
    areas = [('Docencia', 0.81), ('Investigación', 0.74), ('Secretaría', 0.69), ('Biblioteca', 0.62), ('Mantenimiento', 0.43)]
    filas += [['adopcion_area', 'Adopción por área', 'categorica', 'progreso', '%', 'pct', a, coma(v), '0,75', '', '']
              for a, v in areas]
    filas += [['estado', 'Estado de las inscripciones', 'composicion', 'composicion', 'inscripciones', 'num', e, v, '', '', '']
              for e, v in [('Completadas', 2316), ('En curso', 812), ('Sin iniciar', 604)]]
    horas = [round(max(0.3, r.lognormvariate(1.1, 0.55)), 1) for _ in range(180)]
    filas += [['horas_persona', 'Horas por persona en el mes', 'distribucion', 'distribucion', 'horas', 'decimal',
               'p%d' % (i + 1), coma(h), '', '', ''] for i, h in enumerate(horas)]
    escribir('bosque_series.csv', SC, filas)

    # 3 · Norte Analítica: proyectos y finanzas (USD, en-US)
    escribir('norte_kpis.csv', KC, [
        ['ingresos', 'Revenue', '2,184,000', '1,962,000', '2,100,000', 'USD', 'moneda', 'si'],
        ['margen', 'Gross margin', '0.384', '0.402', '0.40', '%', 'pct', 'si'],
        ['a_tiempo', 'Projects on time', '0.82', '0.76', '0.85', '%', 'pct', 'si'],
        ['utilizacion', 'Billable utilization', '0.71', '0.68', '0.75', '%', 'pct', 'si']])
    filas = [['plan', 'Program plan (weeks)', 'plan', 'progreso', 'semanas', 'num', t, a, b, '', '']
             for t, a, b in [('Discovery', 0, 3), ('Design', 2, 6), ('Build', 5, 12), ('Pilot', 11, 14),
                             ('Rollout', 13, 18), ('Close', 17, 19)]]
    filas += [['puente_margen', 'Margin bridge (USD thousands)', 'etapas', 'financiero', 'USD', 'num', n, v, '', '', t]
              for n, v, t in [('Q2 margin', 789, 'total'), ('Price', 64, 'delta'), ('Volume', 112, 'delta'),
                              ('Staff cost', -98, 'delta'), ('Subcontracting', -28, 'delta'), ('Q3 margin', 839, 'total')]]
    filas += [['proyectos', 'Projects: hours vs margin', 'relacion', 'correlacion', 'horas', 'num', n, h, m, z, '']
              for n, h, m, z in [('Retail', 1820, 0.41, 320), ('Banking', 2410, 0.33, 510), ('Health', 960, 0.45, 180),
                                 ('Energy', 1580, 0.29, 290), ('Public sector', 2950, 0.22, 460), ('Education', 720, 0.48, 110),
                                 ('Telecom', 1340, 0.37, 240), ('Logistics', 1105, 0.43, 205)]]
    filas += [['ingresos_mes', 'Revenue by month (USD thousands)', 'temporal', 'tendencia', 'USD', 'num', m, v, '', '', '']
              for m, v in zip(['Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct'],
                              [1610, 1544, 1702, 1688, 1815, 1790, 1866, 1902, 1880, 1945, 1962, 2184])]
    escribir('norte_series.csv', SC, filas)

    conv = os.path.join(SKILL, 'integraciones', 'csv', 'csv_a_datos.py')
    for nombre, loc, mon, per, ant, tit in [
            ('aurora', 'es-CO', 'COP', 'Octubre 2026', 'Septiembre 2026', 'Aurora Logística · Comercial'),
            ('bosque', 'es-ES', 'EUR', 'Octubre 2026', 'Septiembre 2026', 'Bosque Educación · Capacitación'),
            ('norte', 'en-US', 'USD', 'October 2026', 'September 2026', 'Norte Analítica · Projects and finance')]:
        subprocess.run([sys.executable, conv, '--kpis', os.path.join(AQUI, nombre + '_kpis.csv'),
                        '--series', os.path.join(AQUI, nombre + '_series.csv'), '--periodo', per, '--anterior', ant,
                        '--locale', loc, '--moneda', mon, '--titulo', tit,
                        '--descripcion', 'ejemplo de Canaletto', '--ficticio', '--salida', os.path.join(AQUI, nombre + '.json')],
                       check=False)


if __name__ == '__main__':
    main()
