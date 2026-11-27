# -*- coding: utf-8 -*-
"""Galería de las gráficas de reportes-plataforma con datos de ejemplo (inventados, no de clientes).

Genera graficas/galeria/galeria_graficas.pptx y, con --png, una imagen por diapositiva y la hoja de
contactos (exporta con el PowerPoint instalado). Sirve para ver cada gráfica, probar una paleta de marca
y revisar que nada se rompa después de cambiar graficas.py.

    python demo_graficas.py --png
    python demo_graficas.py --primario 23408E --acento E8664D --png     # probar la marca de un cliente
"""
import argparse
import math
import os
import random
import sys

from pptx import Presentation
from pptx.util import Inches

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))
sys.path.insert(0, os.path.join(SKILL, 'motor', 'scripts'))

from graficas import Graficas, paleta, num, pct  # noqa: E402

ANCHO, ALTO = 10.0, 5.625
MESES = ['may', 'jun', 'jul', 'ago', 'sep', 'oct']
CURSOS = [('Seguridad en el trabajo', 156), ('Atención al cliente', 131), ('Inducción corporativa 2026', 118),
          ('Uso de equipo de protección personal', 97), ('Ciberseguridad básica para todo el personal', 84),
          ('Manejo de extintores', 66), ('Primeros auxilios', 47), ('Ética y cumplimiento', 32),
          ('Trabajo en alturas', 18), ('Excel intermedio', 12)]
AREAS = ['Producción', 'Ventas', 'Administración', 'Logística', 'Calidad']


def diapositiva(prs, g, titulo, n, fondo=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    from pptx.dml.color import RGBColor
    s.background.fill.fore_color.rgb = RGBColor.from_string(fondo or g.p['fondo'])
    g._texto(s.shapes, 0.45, 0.3, 9.1, 0.42, titulo, 19, g.p['tinta'], cifra=True, anchor='t')
    g._texto(s.shapes, 0.45, 5.24, 6, 0.2, 'Galería de gráficas · datos de ejemplo', 8, g.p['tinta3'], anchor='t')
    g._texto(s.shapes, 8.55, 5.24, 1.0, 0.2, '%d' % n, 8, g.p['tinta3'], align='r', anchor='t')
    return s


def rotulo(g, s, x, y, w, txt):
    g._texto(s.shapes, x, y, w, 0.22, txt, 10, g.p['tinta2'], anchor='t')


def construir(p_base, p_alt1, p_alt2, p_oscura, salida):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(ANCHO), Inches(ALTO)
    g = Graficas(p_base)
    rnd = random.Random(7)

    # 1 · columnas y ranking
    s = diapositiva(prs, g, 'Octubre cerró con 618 finalizaciones, el mes más alto del semestre', 1)
    rotulo(g, s, 0.45, 0.95, 4.2, 'Finalizaciones por mes')
    g.columnas(s, 0.45, 1.25, 4.2, 3.7, MESES, [212, 298, 265, 318, 402, 618], resaltar=-1)
    rotulo(g, s, 5.15, 0.95, 4.4, 'Cursos con más finalizaciones')
    g.barras(s, 5.15, 1.25, 4.4, 3.75, [c for c, _ in CURSOS[:6]], [v for _, v in CURSOS[:6]], resaltar=0)

    # 2 · línea con área y cifras
    s = diapositiva(prs, g, 'Los usuarios activos crecen 12 meses seguidos', 2)
    rotulo(g, s, 0.45, 0.95, 5.6, 'Usuarios activos por mes')
    activos = [180, 195, 210, 205, 230, 248, 262, 255, 271, 290, 305, 322]
    g.linea(s, 0.45, 1.25, 5.7, 3.75, ['nov', 'dic', 'ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct'],
            [('Activos', activos)])
    g.cifra(s, 6.7, 1.0, 2.85, 1.25, '322', 'Usuarios activos', delta=0.056, periodo='vs septiembre',
            tendencia=activos[-6:])
    g.cifra(s, 6.7, 2.35, 2.85, 1.25, '618', 'Cursos completados', delta=0.537, periodo='vs septiembre',
            tendencia=[212, 298, 265, 318, 402, 618])
    g.cifra(s, 6.7, 3.7, 2.85, 1.25, '1,184 h', 'Horas de formación', delta=-0.042, periodo='vs septiembre',
            tendencia=[980, 1105, 1020, 1190, 1236, 1184])

    # 3 · un porcentaje, cuatro formas
    s = diapositiva(prs, g, 'Un solo porcentaje: cuatro maneras de mostrarlo', 3)
    rotulo(g, s, 0.45, 0.95, 2.1, 'Anillo')
    g.anillo(s, 0.55, 1.35, 1.9, 0.68, etiqueta='adopción')
    rotulo(g, s, 2.85, 0.95, 2.1, 'Medidor')
    g.medidor(s, 2.85, 1.35, 2.0, 0.74, etiqueta='terminó lo inscrito')
    rotulo(g, s, 5.2, 0.95, 2.0, 'Waffle: 68 de cada 100')
    g.waffle(s, 5.25, 1.35, 1.9, 0.68)
    rotulo(g, s, 7.55, 0.95, 2.0, 'Pictograma: 7 de cada 10')
    g.pictograma(s, 7.55, 1.45, 2.0, 0.7, total=10, por_fila=5, alto_max=0.5)
    g._texto(s.shapes, 0.45, 3.75, 6.4, 0.9,
             'Anillo y medidor para una tasa contra su total; waffle y pictograma cuando la frase es "X de cada 100" '
             'o "X de cada 10". Una sola forma por diapositiva.', 10, g.p['tinta2'], ajustar=True, anchor='t')

    # 4 · reparto de un total
    s = diapositiva(prs, g, 'Seis de cada diez inscripciones ya están completas', 4)
    estado = [('Completados', 742), ('En progreso', 238), ('Sin iniciar', 260)]
    rotulo(g, s, 0.45, 0.95, 9, 'Barra segmentada (la forma preferida para un total en partes)')
    g.segmentada(s, 0.45, 1.3, 9.1, estado)
    rotulo(g, s, 0.45, 2.3, 9, 'Dona con separación y extremos redondeados')
    g.dona(s, 0.6, 2.65, 2.35, estado, rotulo_centro='inscripciones')
    rotulo(g, s, 5.7, 2.3, 3.8, 'Total partido en dos (ApexCharts / shadcn)')
    g.segmentada(s, 5.7, 2.7, 3.85, [('Con certificado', 701), ('Sin certificado', 41)], colores=[g.p['primario'], g.p['pista']])

    # 5 · embudo y pesas
    s = diapositiva(prs, g, 'De 1,240 inscritos, 742 completaron', 5)
    rotulo(g, s, 0.45, 0.95, 4.4, 'Embudo de avance')
    g.embudo(s, 0.45, 1.3, 4.5, 3.6, [('Inscritos', 1240), ('Iniciaron', 980), ('Completaron', 742), ('Certificados', 701)])
    rotulo(g, s, 5.3, 0.95, 4.2, 'Usuarios activos por área')
    g.pesas(s, 5.3, 1.25, 4.25, 3.7, AREAS, [118, 64, 41, 37, 22], [142, 59, 48, 45, 28],
            nombres=('Septiembre', 'Octubre'))

    # 6 · radiales y piruletas
    s = diapositiva(prs, g, 'Producción lidera la adopción; Logística va a la mitad', 6)
    rotulo(g, s, 0.45, 0.95, 4.4, 'Adopción por área')
    g.barras_radiales(s, 2.05, 1.3, 3.2, [('Producción', 0.82), ('Ventas', 0.67), ('Administración', 0.59), ('Logística', 0.48)])
    rotulo(g, s, 5.6, 0.95, 4, 'Horas por curso')
    g.piruletas(s, 5.6, 1.3, 3.95, 3.6, [c for c, _ in CURSOS[:7]], [212, 188, 160, 131, 120, 74, 51], resaltar=0)

    # 7 · calendario y mapa de calor
    s = diapositiva(prs, g, 'La actividad se concentra de martes a jueves, entre 9 y 11 de la mañana', 7)
    rotulo(g, s, 0.45, 0.95, 3.4, 'Ingresos por día · octubre 2026')
    por_dia = {}
    for d in range(1, 32):
        dow = (3 + d - 1) % 7          # 1 de octubre de 2026 es jueves (3)
        base = [38, 52, 55, 49, 33, 6, 3][dow]
        por_dia[d] = max(0, int(base + rnd.gauss(0, 7)))
    g.calendario(s, 0.45, 1.25, 3.4, 3.75, 2026, 10, por_dia)
    rotulo(g, s, 4.3, 0.95, 5.2, 'Ingresos por hora y día')
    horas = ['%dh' % h for h in range(7, 20)]
    dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    matriz = []
    for i in range(7):
        fila = []
        for j, h in enumerate(range(7, 20)):
            pico = math.exp(-((h - 10) ** 2) / 4) * 30 + math.exp(-((h - 15) ** 2) / 5) * 18
            peso = [0.8, 1.0, 1.0, 0.95, 0.7, 0.12, 0.06][i]
            fila.append(max(0, int(pico * peso + rnd.gauss(0, 2))))
        matriz.append(fila)
    g.mapa_calor(s, 4.3, 1.25, 5.25, 3.75, dias, horas, matriz)

    # 8 · treemap y rango
    s = diapositiva(prs, g, 'Un curso concentra la quinta parte de las finalizaciones', 8)
    rotulo(g, s, 0.45, 0.95, 4.6, 'Finalizaciones por curso')
    g.treemap(s, 0.45, 1.3, 4.6, 3.65, CURSOS)
    rotulo(g, s, 5.4, 0.95, 4.1, 'Notas por curso (mínimo, 50% central, mediana, máximo)')
    g.rango(s, 5.4, 1.3, 4.15, 3.65, ['Seguridad', 'Atención', 'Inducción', 'Protección', 'Extintores'],
            [dict(min=40, p25=68, mediana=80, p75=90, max=100), dict(min=55, p25=74, mediana=84, p75=92, max=100),
             dict(min=80, p25=80, mediana=100, p75=100, max=100), dict(min=30, p25=60, mediana=72, p75=85, max=98),
             dict(min=62, p25=78, mediana=88, p75=94, max=100)])

    # 9 · crestas
    s = diapositiva(prs, g, 'Cuánto tarda la gente en terminar cada curso', 9)
    grupos = []
    for nombre, media, sd in [('Seguridad en el trabajo', 1.2, 0.35), ('Atención al cliente', 2.1, 0.6),
                              ('Inducción corporativa', 0.8, 0.2), ('Protección personal', 1.6, 0.5),
                              ('Ciberseguridad básica', 2.8, 0.9), ('Primeros auxilios', 3.4, 0.7)]:
        grupos.append((nombre, [max(0.1, rnd.gauss(media, sd)) for _ in range(140)]))
    g.crestas(s, 0.45, 1.0, 9.1, 4.05, grupos, minimo=0, maximo=5, formato=lambda v: num(v, 0), unidad=' h')

    # 10 · línea de tiempo y columnas agrupadas
    s = diapositiva(prs, g, 'El lanzamiento va en la tercera oleada', 10)
    g.linea_tiempo(s, 0.45, 0.95, 9.1, 1.9, [('3 ago', 'Piloto', '58 personas'), ('24 ago', 'Oleada 1: planta', '212'),
                                             ('14 sep', 'Oleada 2: oficinas', '164'), ('5 oct', 'Oleada 3: ventas', '121'),
                                             ('26 oct', 'Cierre y certificados', None)], actual=3)
    rotulo(g, s, 0.45, 3.0, 9, 'Activos por área, septiembre y octubre (dos series: leyenda arriba)')
    g.columnas(s, 0.45, 3.25, 9.1, 1.9, ['Producción', 'Ventas', 'Administración', 'Logística', 'Calidad'],
               [[118, 64, 41, 37, 22], [142, 59, 48, 45, 28]], series=['Septiembre', 'Octubre'])

    # 11 · la misma gráfica con tres marcas
    s = diapositiva(prs, g, 'La misma gráfica toma los colores de cada marca', 11)
    for i, pal in enumerate([p_base, p_alt1, p_alt2]):
        gi = Graficas(pal)
        y = 0.95 + i * 1.42
        gi.columnas(s, 0.45, y, 3.3, 1.3, MESES, [212, 298, 265, 318, 402, 618], resaltar=-1, valores_visibles='resaltada',
                    eje=False)
        gi.anillo(s, 4.2, y + 0.05, 1.22, 0.68, etiqueta='adopción')
        gi.barras(s, 5.85, y + 0.02, 3.7, 1.25, [c for c, _ in CURSOS[:3]], [v for _, v in CURSOS[:3]])

    # 12 · fondo oscuro
    go = Graficas(p_oscura)
    s = diapositiva(prs, go, 'Sobre fondo oscuro, las tintas y pistas se recalculan solas', 12, fondo=p_oscura['fondo'])
    rotulo(go, s, 0.45, 0.95, 4, 'Finalizaciones por mes')
    go.columnas(s, 0.45, 1.25, 4.0, 3.7, MESES, [212, 298, 265, 318, 402, 618], resaltar=-1)
    go.anillo(s, 4.85, 1.4, 1.8, 0.68, etiqueta='adopción')
    go.cifra(s, 7.0, 1.3, 2.55, 1.3, '322', 'Usuarios activos', delta=0.056, periodo='vs septiembre', tendencia=activos[-6:])
    go.segmentada(s, 4.85, 3.75, 4.7, estado)

    os.makedirs(os.path.dirname(salida), exist_ok=True)
    prs.save(salida)
    return salida


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--primario', default='008C99')
    ap.add_argument('--acento', default='C27A12')
    ap.add_argument('--salida', default=os.path.join(SKILL, 'graficas', 'galeria', 'galeria_graficas.pptx'))
    ap.add_argument('--png', action='store_true', help='exportar cada diapositiva a PNG con PowerPoint')
    a = ap.parse_args()
    p_base = paleta(a.primario, acento=a.acento)
    p_alt1 = paleta('3554B0', acento='E8664D')
    p_alt2 = paleta('2E7D4F', acento='BA7F0A')
    p_osc = paleta('2BA597', acento='C4862A', fondo='1E2427')
    out = construir(p_base, p_alt1, p_alt2, p_osc, a.salida)
    print('Galería:', out)
    if a.png:
        from rm.render import exportar_png, hoja_contactos
        carpeta = os.path.dirname(out)
        pngs = exportar_png(out, carpeta)
        hoja = hoja_contactos(pngs, os.path.join(carpeta, 'hoja_de_contactos.png'), columnas=3, ancho=640)
        print('PNG:', len(pngs), '| hoja:', hoja)


if __name__ == '__main__':
    main()
