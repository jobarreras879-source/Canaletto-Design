# -*- coding: utf-8 -*-
"""Kit de gráficas: cada función con datos típicos, vacíos, de un solo dato y extremos (método de break-ui).

Comprueba que nada se rompa, que nada salga del lienzo (con la revisión automática) y que los datos que no
encajan se informen en lugar de cambiarse.
"""
import os
import unittest

from _comun import TMP, deck_vacio

import graficas as G
from graficas import DatosNoValidos, Graficas, paleta

LARGO = 'Capacitación_obligatoria_de_seguridad_industrial_para_planta_norte_2026_versión_final'
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun']


def casos():
    """(nombre, función que dibuja en (g, s) dentro de una caja de 4.5 × 2.2 in)."""
    x, y, w, h = 0.45, 1.0, 4.5, 2.2
    return [
        ('columnas', lambda g, s: g.columnas(s, x, y, w, h, MESES, [212, 298, 265, 318, 402, 618], resaltar=-1)),
        ('columnas_series', lambda g, s: g.columnas(s, x, y, w, h, ['A', 'B', 'C'], [[1, 2, 3], [3, 2, 1]], series=['x', 'y'])),
        ('columnas_nulos_meta', lambda g, s: g.columnas(s, x, y, w, h, MESES, [1, None, 3, 4, None, 6], referencias=[(4, 'Meta')])),
        ('columnas_promedio', lambda g, s: g.columnas(s, x, y, w, h, MESES, [5, 6, 7, 8, 9, 10], referencias='promedio')),
        ('columnas_grandes', lambda g, s: g.columnas(s, x, y, w, h, MESES, [98450, 104220, 125430, 999999, 1, 0])),
        ('columnas_vacia', lambda g, s: g.columnas(s, x, y, w, h, [], [])),
        ('barras', lambda g, s: g.barras(s, x, y, w, h, [LARGO] + ['Curso %d' % i for i in range(14)], [500] + list(range(14)))),
        ('barras_vacia', lambda g, s: g.barras(s, x, y, w, h, [], [])),
        ('piruletas', lambda g, s: g.piruletas(s, x, y, w, h, ['a', 'b', LARGO], [3, 2, 1])),
        ('pesas', lambda g, s: g.pesas(s, x, y, w, h, ['Único'], [1], [1])),
        ('linea', lambda g, s: g.linea(s, x, y, w, h, MESES, [('Activos', [1, 2, 3, 4, 5, 6])])),
        ('linea_huecos_negativos', lambda g, s: g.linea(s, x, y, w, h, MESES, [('Δ', [-12.5, 8, None, 14, -3, 22])], minimo_cero=False)),
        ('linea_un_punto', lambda g, s: g.linea(s, x, y, w, h, ['oct'], [('Activos', [1])])),
        ('linea_cuatro_series', lambda g, s: Graficas(paleta('008C99', acento='C27A12', extra=('4A5BC4', 'B04F86'))).linea(
            s, x, y, w, h, MESES, [('s%d' % i, [i + j for j in range(6)]) for i in range(4)])),
        ('minilinea', lambda g, s: g.minilinea(s, x, y, 1.5, 0.4, [1, 3, 2, 5])),
        ('anillo_0_y_100', lambda g, s: (g.anillo(s, x, y, 1.4, 0.0), g.anillo(s, x + 2, y, 1.4, 1.0))),
        ('medidor', lambda g, s: g.medidor(s, x, y, 2.0, 0.999, barrido=180)),
        ('segmentada', lambda g, s: g.segmentada(s, x, y, w, [('A', 742), ('B', 238), ('C', 0)])),
        ('dona', lambda g, s: g.dona(s, x, y, 1.8, [(LARGO, 125430), ('B', 1)], rotulo_centro='total')),
        ('waffle', lambda g, s: g.waffle(s, x, y, 1.4, 0.68)),
        ('pictograma', lambda g, s: g.pictograma(s, x, y, 2.0, 0.7)),
        ('barras_radiales', lambda g, s: g.barras_radiales(s, x, y, 2.0, [('A', 0.82), ('B', 0.4)])),
        ('embudo', lambda g, s: g.embudo(s, x, y, w, h, [('Inscritos', 1240), ('Iniciaron', 980), ('Completaron', 0)])),
        ('mapa_calor', lambda g, s: g.mapa_calor(s, x, y, w, h, ['L', 'M'], ['7h', '8h', '9h'], [[1, 2, 3], [0, 0, 9]])),
        ('calendario', lambda g, s: g.calendario(s, x, y, 2.4, 2.2, 2026, 2, {1: 3, 28: 9})),
        ('treemap', lambda g, s: g.treemap(s, x, y, w, h, [('a', 5), ('b', 3), ('c', 1)])),
        ('treemap_vacio', lambda g, s: g.treemap(s, x, y, w, h, [])),
        ('crestas', lambda g, s: g.crestas(s, x, y, w, h, [('a', [1, 2, 2, 3, 3, 3, 4]), ('b', [2, 3, 4, 4, 5])])),
        ('rango', lambda g, s: g.rango(s, x, y, w, h, ['a', 'b'], [dict(min=10, p25=40, mediana=60, p75=80, max=100), dict(min=50, p25=60, mediana=70, p75=80, max=90)])),
        ('cifra', lambda g, s: g.cifra(s, x, y, 2.6, 1.1, '1,234,567', 'Usuarios', delta=-0.05, periodo='vs sep', tendencia=[1, 2, 3])),
        ('linea_tiempo', lambda g, s: g.linea_tiempo(s, x, y, w, h, [('1 ago', 'Piloto', '58'), ('2 sep', LARGO, None)])),
        ('apiladas', lambda g, s: g.apiladas(s, x, y, w, h, ['A', 'B', 'C'], [('x', [5, 0, 1]), ('y', [3, 0, 0])])),
        ('apiladas_barras_100', lambda g, s: g.apiladas(s, x, y, w, h, [LARGO, 'B'], [('x', [5, 1]), ('y', [3, 0])],
                                                         orientacion='barras', porcentaje=True, colores='ordinal')),
        ('divergentes', lambda g, s: g.divergentes(s, x, y, w, h, [LARGO, 'B', 'C'], [1250000, 0, -980000])),
        ('cascada', lambda g, s: g.cascada(s, x, y, w, h, [('Inicio', 1180, 'total'), ('Altas', 64, 'delta'), ('Bajas', -21, 'delta'),
                                                         ('Cierre con un nombre largo', 1223, 'total')], base_cero=False)),
        ('bala', lambda g, s: g.bala(s, x, y, w, h, ['a', 'b', 'c'], [0.001, 1.0, 1.35], 0.75)),
        ('pendiente', lambda g, s: g.pendiente(s, x, y, w, h, ['Igual', 'Baja'], [5, 9], [5, -2], resaltar=1)),
        ('histograma', lambda g, s: g.histograma(s, x, y, w, h, [0.5, 1.2, None, 3.3, 2.2, 9.9, 4.1] * 5)),
        ('histograma_un_valor', lambda g, s: g.histograma(s, x, y, w, h, [5.0])),
        ('dispersion', lambda g, s: g.dispersion(s, x, y, w, h, [('a', 10, 0.5, 3), ('b', 200, 0.9, 30), (LARGO, 120, 0.1, 9)],
                                                 tamanos=True, tendencia=True, cuadrantes=True, resaltar=(LARGO,))),
        ('gantt', lambda g, s: g.gantt(s, x, y, w, h, [('Piloto', 0, 3), (LARGO, 2, 2), ('Cierre', 3, 9)], hoy=4)),
    ]


class TestGraficas(unittest.TestCase):
    def test_cada_funcion_dibuja_y_no_sale_del_lienzo(self):
        from lint_pptx import revisar
        g = Graficas(paleta('008C99', acento='C27A12'))
        for nombre, dibujar in casos():
            with self.subTest(nombre):
                prs, s = deck_vacio()
                dibujar(g, s)
                ruta = os.path.join(TMP, 'g_%s.pptx' % nombre)
                prs.save(ruta)
                r = revisar(ruta)
                errores = [h for h in r['hallazgos'] if h['severidad'] == 'error' and h['tipo'] in ('fuera', 'desborde', 'letra')]
                self.assertEqual(errores, [], nombre)

    def test_todas_las_funciones_publicas_tienen_caso(self):
        import inspect
        publicas = {n for n, f in inspect.getmembers(Graficas, inspect.isfunction) if not n.startswith('_')} - {'t', 'leyenda'}
        cubiertas = {n.split('_')[0] if n.split('_')[0] in publicas else n for n, _ in casos()}
        cubiertas |= {n for n in publicas if any(c.startswith(n) for c, _ in casos())}
        self.assertEqual(publicas - cubiertas, set())

    def test_fondo_oscuro(self):
        g = Graficas(paleta('2BA597', acento='C4862A', fondo='1E2427'))
        for nombre, dibujar in casos()[:12]:
            prs, s = deck_vacio()
            dibujar(g, s)

    def test_textos_en_ingles(self):
        g = Graficas(paleta('3554B0'), idioma='en')
        prs, s = deck_vacio()
        g.gantt(s, 0.5, 1, 4, 2, [('A', 0, 2)], hoy=1)
        g.columnas(s, 5, 1, 4, 2, ['a', 'b'], [1, None])
        textos = ' '.join(sh.text_frame.text for grupo in s.shapes for sh in grupo.shapes if sh.has_text_frame)
        for palabra in ('Done', 'Today', 'n/a', 'W1'):
            self.assertIn(palabra, textos)
        self.assertNotIn('Hoy', textos)


class TestDatosQueNoEncajan(unittest.TestCase):
    def setUp(self):
        self.g = Graficas(paleta('008C99', acento='C27A12'))
        self.prs, self.s = deck_vacio()

    def test_negativos_en_columnas(self):
        with self.assertRaises(DatosNoValidos):
            self.g.columnas(self.s, 0, 0, 4, 2, ['a', 'b'], [3, -1])

    def test_vacios_en_barras(self):
        with self.assertRaises(DatosNoValidos):
            self.g.barras(self.s, 0, 0, 4, 2, ['a', 'b'], [3, None])

    def test_texto_no_numerico(self):
        with self.assertRaises(DatosNoValidos):
            self.g.columnas(self.s, 0, 0, 4, 2, ['a'], ['12'])

    def test_cascada_que_no_suma(self):
        with self.assertRaises(DatosNoValidos):
            self.g.cascada(self.s, 0, 0, 4, 2, [('Inicio', 100, 'total'), ('Altas', 10, 'delta'), ('Cierre', 120, 'total')])
        self.g.cascada(self.s, 0, 0, 4, 2, [('Inicio', 100, 'total'), ('Altas', 10, 'delta'), ('Cierre', 120, 'total')], verificar=False)

    def test_gantt_al_reves(self):
        with self.assertRaises(DatosNoValidos):
            self.g.gantt(self.s, 0, 0, 4, 2, [('A', 5, 2)])

    def test_demasiadas_partes(self):
        with self.assertRaises(DatosNoValidos):
            self.g.apiladas(self.s, 0, 0, 4, 2, ['a'], [('s%d' % i, [1]) for i in range(6)])

    def test_mas_series_que_colores(self):
        with self.assertRaises(ValueError):
            self.g.linea(self.s, 0, 0, 4, 2, ['a', 'b'], [('s%d' % i, [1, 2]) for i in range(3)])

    def test_los_datos_no_se_modifican(self):
        valores = [1, None, 3]
        copia = list(valores)
        self.g.columnas(self.s, 0, 0, 4, 2, ['a', 'b', 'c'], valores)
        self.assertEqual(valores, copia)

    def test_histograma_anota_faltantes(self):
        self.g.histograma(self.s, 0, 0, 4, 2, [1, 2, None, None, 3])
        textos = [sh.text_frame.text for sh in self.s.shapes[-1].shapes if sh.has_text_frame]
        self.assertTrue(any('2 sin dato' in t for t in textos), textos)


class TestFormatos(unittest.TestCase):
    def test_num_y_signo(self):
        self.assertEqual(G.num(1224), '1,224')
        self.assertEqual(G.num(-8), '−8')
        self.assertEqual(G.con_signo(12), '+12')
        self.assertEqual(G.pct(0.634), '63%')
        self.assertEqual(G.num(2.5), '3')                 # redondeo comercial, no al par
        self.assertEqual(G.pct(0.125, 1), '12.5%')

    def test_locales(self):
        self.assertEqual(G.numero(1224.5, 1, 'es-ES'), '1.224,5')
        self.assertEqual(G.numero(1224.5, 1, 'en-US'), '1,224.5')
        self.assertEqual(G.numero(-3, 0, 'pt-BR'), '−3')

    def test_monedas(self):
        self.assertEqual(G.moneda(1250000, 'EUR', locale='es-ES', compacta=True), '1,3 M €')
        self.assertEqual(G.moneda(1500, 'USD', locale='en-US'), 'US$1,500')
        self.assertEqual(G.moneda(-20, 'MXN'), '−$20')
        f = G.formatos('pt-BR', 'BRL')
        self.assertEqual(f['moneda'](1234.5, 2), 'R$1.234,50')

    def test_recortar_nunca_pasa_el_ancho(self):
        t = G.recortar(LARGO, 1.0, 9)
        self.assertTrue(t.endswith('…'))
        self.assertLessEqual(G.ancho_texto(t, 9), 1.0 + 1e-6)


class TestPaleta(unittest.TestCase):
    def test_tintas_con_contraste(self):
        for fondo in ('FFFFFF', '1E2427', 'FBFAF6'):
            p = paleta('008C99', acento='C27A12', fondo=fondo)
            self.assertGreaterEqual(G.contraste(p['tinta'], p['fondo']), 7.0, fondo)
            self.assertGreaterEqual(G.contraste(p['tinta3'], p['fondo']), 4.5, fondo)


if __name__ == '__main__':
    unittest.main()
