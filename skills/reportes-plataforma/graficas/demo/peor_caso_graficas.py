# -*- coding: utf-8 -*-
"""Peor caso de las gráficas (método de break-ui): datos al límite, vacíos y todo en 1.

Córrelo cada vez que cambies graficas.py y mira las tres diapositivas: nada debe salirse de su caja,
encimarse ni romperse. Salida: graficas/galeria/peor_caso/ (PPTX, PNG y hoja de contactos).

    python peor_caso_graficas.py
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))
sys.path.insert(0, os.path.join(SKILL, 'motor', 'scripts'))

from graficas import Graficas, paleta, formatos, numero, pct  # noqa: E402
from demo_graficas import diapositiva  # noqa: E402

LARGO = 'Capacitación_obligatoria_de_seguridad_industrial_para_planta_norte_2026_versión_final'


def main():
    g = Graficas(paleta('008C99', acento='C27A12'))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)

    # 1 · al límite
    s = diapositiva(prs, g, 'Al límite: cifras de 6 dígitos, nombres sin espacios, muchas filas', 1)
    meses = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
    grandes = [98450, 104220, 125430, 118900, 99870, 131200, 142380, 128760, 151090, 163400, 158210, 171950]
    g.columnas(s, 0.45, 0.95, 4.3, 2.0, meses, grandes, resaltar=-1)
    cursos = [(LARGO, 125430)] + [('Curso %d con un nombre bastante largo para la columna' % i, 9000 - i * 500) for i in range(1, 14)]
    g.barras(s, 5.1, 0.95, 4.45, 2.0, [c for c, _ in cursos], [v for _, v in cursos], max_filas=6)
    g.linea(s, 0.45, 3.1, 4.3, 2.0, meses, [('Activos', grandes)])
    g.dona(s, 5.1, 3.15, 1.8, [(LARGO, 125430), ('En progreso con un nombre largo', 98450), ('Sin iniciar', 1)],
           rotulo_centro='inscripciones', ancho_leyenda=2.5)

    # 2 · vacío
    s = diapositiva(prs, g, 'Vacío: un mes sin actividad', 2)
    g.columnas(s, 0.45, 0.95, 3.0, 1.8, ['ago', 'sep', 'oct'], [0, 0, 0], resaltar=-1)
    g.barras(s, 3.7, 0.95, 2.6, 1.8, [], [])
    g.anillo(s, 6.6, 0.95, 1.4, 0.0, etiqueta='adopción')
    g.medidor(s, 8.15, 0.95, 1.4, 0.0, etiqueta='finalización')
    g.dona(s, 0.45, 3.05, 1.6, [('Completados', 0), ('En progreso', 0), ('Sin iniciar', 0)], rotulo_centro='inscripciones', leyenda=False)
    g.segmentada(s, 2.4, 3.15, 3.3, [('Completados', 0), ('En progreso', 0), ('Sin iniciar', 0)])
    g.embudo(s, 2.4, 3.75, 3.3, 1.35, [('Inscritos', 0), ('Iniciaron', 0), ('Completaron', 0)])
    g.treemap(s, 6.0, 3.05, 1.6, 2.0, [])
    g.calendario(s, 7.85, 2.95, 1.7, 2.15, 2026, 10, {})

    # 3 · todo en 1
    s = diapositiva(prs, g, 'Todo en 1: una sola categoría, un solo punto, el 100%', 3)
    g.columnas(s, 0.45, 0.95, 2.2, 1.8, ['oct'], [1], resaltar=-1)
    g.barras(s, 2.9, 0.95, 2.6, 0.8, ['Único curso'], [1])
    g.anillo(s, 5.8, 0.95, 1.4, 1.0, etiqueta='adopción')
    g.medidor(s, 7.45, 0.95, 1.4, 1.0, etiqueta='finalización')
    g.waffle(s, 2.9, 1.95, 0.95, 1.0)
    g.pictograma(s, 4.05, 2.0, 1.5, 1.0, total=5)
    g.dona(s, 0.45, 3.0, 1.6, [('Completados', 1)], rotulo_centro='inscripción', ancho_leyenda=1.8)
    g.segmentada(s, 4.1, 3.0, 2.4, [('Completados', 1)])
    g.linea(s, 4.1, 3.6, 2.4, 1.5, ['oct'], [('Activos', [1])])
    g.cifra(s, 6.9, 2.6, 2.6, 1.1, '1', 'Usuario activo', delta=0, periodo='vs septiembre', tendencia=[1, 1])
    g.pesas(s, 6.9, 3.75, 2.65, 1.35, ['Único'], [1], [1])

    # 4 · gráficas nuevas al límite, vacías y con un solo dato
    s = diapositiva(prs, g, 'Gráficas nuevas: al límite, vacías y con un solo dato', 4)
    g.apiladas(s, 0.45, 0.95, 3.0, 1.9, [LARGO, 'B', 'C'], [('Completados', [125430, 1, 0]), ('Sin iniciar', [98450, 0, 0])])
    g.apiladas(s, 3.65, 0.95, 2.9, 1.9, ['Único'], [('Completados', [1])], orientacion='barras', porcentaje=True)
    g.divergentes(s, 6.75, 0.95, 2.8, 1.9, [LARGO, 'Sin cambio', 'Baja fuerte'], [1250000, 0, -980000])
    g.cascada(s, 0.45, 3.05, 3.0, 2.05, [('Inicio', 0, 'total'), ('Altas', 0, 'delta'), ('Cierre', 0, 'total')])
    g.histograma(s, 3.65, 3.05, 2.9, 2.05, [5.0])
    g.gantt(s, 6.75, 3.05, 2.8, 2.05, [(LARGO, 0, 0)], hoy=0)

    # 5 · idiomas, monedas, decimales, negativos, huecos y paleta de bajo contraste
    s = diapositiva(prs, g, 'Idiomas, monedas, negativos, huecos y bajo contraste', 5)
    f_es = formatos('es-ES', 'EUR')
    g.columnas(s, 0.45, 0.95, 3.0, 1.9, ['T1', 'T2', 'T3', 'T4'], [1250000.5, 980000.25, None, 2400000.75],
               formato=f_es['moneda_compacta'], resaltar=-1)
    f_br = formatos('pt-BR', 'BRL')
    g.barras(s, 3.65, 0.95, 2.9, 1.9, ['Treinamento de segurança do trabalho', 'Atendimento ao cliente', 'Integração'],
             [1234.56, 987.6, 12.3], formato=lambda v: f_br['moneda'](v, 2))
    g.linea(s, 6.75, 0.95, 2.8, 1.9, ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            [('Net change', [-12.5, 8.25, None, 14.0, -3.75, 22.5])], minimo_cero=False, formato=lambda v: numero(v, 1, 'en-US'))
    g.bala(s, 0.45, 3.05, 3.0, 2.05, ['Casi nada', 'Todo', 'Por encima'], [0.001, 1.0, 1.35], 0.75, maximo=1.0,
           formato=lambda v: pct(v, 1))
    baja = Graficas(paleta('F2E94E', acento='F7D9A8'))      # amarillo pálido: el validador de dataviz lo rechaza
    baja.columnas(s, 3.65, 3.05, 2.9, 1.75, ['a', 'b', 'c'], [3, 5, 8], resaltar=-1)
    g._texto(s.shapes, 3.65, 4.85, 2.9, 0.3, 'Paleta de bajo contraste: el texto se ajusta solo, las barras no. '
             'Corre validate_palette.js y usa un paso más oscuro.', 7.5, g.p['tinta3'], ajustar=True, anchor='t')
    g.pendiente(s, 6.75, 3.05, 2.8, 2.05, ['Idéntico', 'Abajo'], [5, 9], [5, -2], nombres=('Antes', 'Después'))

    salida_dir = os.path.join(SKILL, 'graficas', 'galeria', 'peor_caso')
    os.makedirs(salida_dir, exist_ok=True)
    out = os.path.join(salida_dir, 'peor_caso_graficas.pptx')
    prs.save(out)
    from rm.render import exportar_png, hoja_contactos
    pngs = exportar_png(out, salida_dir)
    print('Peor caso:', hoja_contactos(pngs, os.path.join(salida_dir, 'hoja_de_contactos.png'), columnas=1, ancho=1200))


if __name__ == '__main__':
    main()
