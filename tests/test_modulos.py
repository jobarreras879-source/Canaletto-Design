# -*- coding: utf-8 -*-
"""Selector, datos e integraciones, perfiles de marca, revisión, puntuación y generadores."""
import copy
import json
import os
import subprocess
import sys
import unittest

from _comun import TMP, deck_vacio, ruta


class TestSelector(unittest.TestCase):
    def setUp(self):
        from selector import elegir
        self.elegir = elegir

    def primera(self, objetivo, **r):
        return next(o['funcion'] for o in self.elegir(objetivo, **r) if o['funcion'])

    def test_casos(self):
        self.assertEqual(self.primera('comparacion', categorias=8, nombres_largos=True), 'barras')
        self.assertEqual(self.primera('comparacion', categorias=5, negativos=True), 'divergentes')
        self.assertEqual(self.primera('tendencia', categorias=12), 'linea')
        self.assertEqual(self.primera('tendencia', categorias=6), 'columnas')
        self.assertEqual(self.primera('composicion', categorias=3), 'segmentada')
        self.assertEqual(self.primera('composicion', categorias=3, totales=4, porcentaje=True), 'apiladas')
        self.assertEqual(self.primera('correlacion', valores=20), 'dispersion')
        self.assertEqual(self.primera('progreso', meta=True), 'bala')
        self.assertEqual(self.primera('progreso', tareas=True), 'gantt')
        self.assertEqual(self.primera('financiero', conciliacion=True), 'cascada')
        self.assertEqual(self.primera('financiero', negativos=True), 'divergentes')
        self.assertEqual(self.primera('distribucion', valores=200), 'histograma')
        self.assertEqual(self.primera('geografico'), 'barras')
        self.assertEqual(self.primera('kpi', porcentaje=True, de_cada=True), 'pictograma')

    def test_sinonimos_y_errores(self):
        self.assertEqual(self.primera('evolución', categorias=12), 'linea')
        with self.assertRaises(ValueError):
            self.elegir('astrologia')

    def test_nunca_propone_rechazadas_ni_inexistentes(self):
        from graficas import Graficas
        with open(ruta('graficas', 'catalogo.json'), encoding='utf-8') as f:
            cat = json.load(f)
        for obj in cat['categorias']:
            for o in self.elegir(obj, categorias=5, series=2, negativos=True, meta=True, valores=50):
                if o['funcion']:
                    self.assertTrue(hasattr(Graficas, o['funcion']))
                    self.assertNotEqual(o.get('estado'), 'rechazada')

    def test_avisa_cuando_no_hay_grafica(self):
        props = self.elegir('tendencia', categorias=12, series=6)
        self.assertIsNone(props[0]['funcion'])


class TestDatos(unittest.TestCase):
    def test_csv_con_locale_y_vacios(self):
        import csv_a_datos
        kp = os.path.join(TMP, 'k.csv')
        se = os.path.join(TMP, 's.csv')
        with open(kp, 'w', encoding='utf-8') as f:
            f.write('id,nombre,valor,anterior,formato\nventas,Ventas,"1.234,5",,moneda\nadop,Adopción,"71,2%",,pct\n')
        with open(se, 'w', encoding='utf-8') as f:
            f.write('serie,nombre,tipo,x,y\nm,Meses,temporal,ene,"1.000"\nm,Meses,temporal,feb,\n')
        ds = csv_a_datos.convertir(kp, se, 'Oct', locale='es-ES', moneda='EUR')
        self.assertEqual(ds['kpis'][0]['valor'], 1234.5)
        self.assertAlmostEqual(ds['kpis'][1]['valor'], 0.712)
        self.assertNotIn('anterior', ds['kpis'][0])
        self.assertEqual(ds['series'][0]['puntos'][1]['y'], None)
        self.assertEqual(ds['series'][0]['puntos'][0]['y'], 1000)

    def test_csv_numero_ilegible_se_detiene(self):
        import csv_a_datos
        with self.assertRaises(SystemExit):
            csv_a_datos.numero('doce', 'es-MX', 'prueba')

    def test_validador_no_modifica_y_avisa(self):
        from validar_datos import revisar
        with open(ruta('datos', 'ejemplos', 'bosque.json'), encoding='utf-8') as f:
            ds = json.load(f)
        antes = copy.deepcopy(ds)
        err, av = revisar(ds)
        self.assertEqual(err, [])
        self.assertTrue(any('sin dato' in a for a in av))
        self.assertEqual(ds, antes)

    def test_validador_detecta_datos_personales_y_porcentajes(self):
        from validar_datos import revisar
        ds = {'version': 1, 'fuente': {'tipo': 'manual'}, 'periodo': {'etiqueta': 'X'},
              'kpis': [{'id': 'a', 'nombre': 'A', 'valor': 75, 'formato': 'pct'}],
              'series': [{'id': 's', 'nombre': 'S', 'tipo': 'categorica', 'puntos': [{'x': 'ana@ejemplo.com', 'y': 1}]}]}
        err, av = revisar(ds)
        self.assertTrue(any('personales' in e for e in err))
        self.assertTrue(any('0–100' in a for a in av))

    def test_validador_no_confunde_cifras_con_telefonos(self):
        from validar_datos import revisar
        ds = {'version': 1, 'fuente': {'tipo': 'manual'}, 'periodo': {'etiqueta': '2026-10-01'},
              'kpis': [{'id': 'v', 'nombre': 'Ventas', 'valor': 1842500000}], 'series': []}
        self.assertEqual(revisar(ds)[0], [])

    def test_adaptador_talentlms_sin_datos_personales(self):
        import talentlms_a_datos
        motor = {'nombre': 'Cliente ficticio', 'anio': 2026, 'mes': 10, 'mes_nombre': 'Octubre', 'mes_ant_nombre': 'Septiembre',
                 'anio_ant': 2026, 'actual': {'registrados': 100, 'activos': 60, 'completados': 40, 'en_progreso': 10,
                                               'no_iniciados': 5, 'horas': 80.5, 'adopcion': 0.6},
                 'anterior': {'activos': 50, 'completados': None}, 'top_cursos': [['Curso A', 30]],
                 'top_usuarios': [['Persona Ficticia', 9]], 'detalle': [['Persona', 'p@ejemplo.com', 'Curso A', '', 1, '']],
                 'horas_curso': [['Curso A', 50.2, 20]], 'notas': [], 'alertas': ['una']}
        ds = talentlms_a_datos.convertir(motor)
        texto = json.dumps(ds, ensure_ascii=False)
        self.assertNotIn('Persona', texto)
        self.assertNotIn('@', texto)
        from validar_datos import revisar
        self.assertEqual(revisar(ds)[0], [])
        activos = next(k for k in ds['kpis'] if k['id'] == 'activos')
        self.assertEqual(activos['anterior'], 50)
        self.assertNotIn('anterior', next(k for k in ds['kpis'] if k['id'] == 'completados'))


class TestMarca(unittest.TestCase):
    def test_perfiles_cargan_y_pasan(self):
        from marca import cargar, listar, revisar
        for pid in ('canaletto', 'demo_aurora', 'demo_bosque', 'demo_norte'):
            self.assertIn(pid, listar())
            err, av = revisar(cargar(pid))
            self.assertEqual(err, [], pid)

    def test_detecta_contraste_y_fuentes(self):
        from marca import cargar, revisar
        p = cargar('canaletto')
        p['color'] = dict(p['color'], primario='F2E94E', acento='F7E06A', tinta='BBBBBB')
        p['tipografia'] = dict(p['tipografia'], texto='Comic Neue')
        err, av = revisar(p)
        self.assertTrue(any('contraste' in e for e in err))
        self.assertTrue(any('WCAG' in a for a in av))
        self.assertTrue(any('Comic Neue' in a for a in av))

    def test_idioma_del_perfil(self):
        from marca import cargar, graficas_de
        self.assertEqual(graficas_de(cargar('demo_norte')).idioma, 'en')
        self.assertEqual(graficas_de(cargar('demo_bosque')).idioma, 'es')

    def test_perfil_invalido(self):
        import esquemas
        err, _ = esquemas.validar({'id': 'X Mayúscula', 'nombre': 'x', 'color': {'primario': 'zzz'}, 'tipografia': {}}, 'marca')
        self.assertGreaterEqual(len(err), 2)


class TestRevision(unittest.TestCase):
    def test_lint_detecta_defectos_sembrados(self):
        from lint_pptx import revisar
        from marca import cargar
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches, Pt
        prs, s = deck_vacio()

        def caja(x, y, w, h, t, pt=11):
            tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
            tb.text_frame.word_wrap = True
            r = tb.text_frame.paragraphs[0].add_run()
            r.text, r.font.size = t, Pt(pt)
        caja(0.45, 0.3, 6, 0.5, 'Título')
        caja(0.48, 1.0, 4, 0.4, 'Casi alineado')
        caja(8.5, 2.0, 2.2, 0.4, 'Se sale por la derecha')
        caja(0.45, 2.0, 2, 0.3, 'Diminuto', pt=5.5)
        caja(0.45, 3.0, 1.5, 0.3, 'Un párrafo muy largo que no cabe de ninguna manera en una caja tan pequeña como esta')
        caja(3.0, 3.0, 3, 0.5, 'Encima A')
        caja(3.2, 3.1, 3, 0.5, 'Encima B')
        caja(0.45, 4.5, 3, 0.3, 'TODO revisar')
        f = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.5), Inches(4), Inches(1), Inches(0.5))
        f.fill.solid()
        f.fill.fore_color.rgb = RGBColor.from_string('22DD22')
        p = os.path.join(TMP, 'defectos.pptx')
        prs.save(p)
        tipos = {h['tipo'] for h in revisar(p, cargar('canaletto'))['hallazgos']}
        self.assertEqual({'fuera', 'letra', 'desborde', 'encimado', 'alineacion', 'sospechoso', 'margen', 'color'} - tipos, set())

    def test_puntuacion_parcial_y_completa(self):
        from puntuar import PESOS, puntuar
        self.assertEqual(sum(PESOS.values()), 100)
        lint = {'hallazgos': [{'tipo': 'letra', 'severidad': 'error', 'diapositiva': 1, 'mensaje': 'x'}]}
        r = puntuar(lint)
        self.assertFalse(r['completa'])
        self.assertFalse(r['cumple'])
        ev = {'criterios': {c: {'nota': 10} for c in PESOS}}
        r = puntuar(lint, ev)
        self.assertTrue(r['completa'])
        leg = next(c for c in r['criterios'] if c['criterio'] == 'legibilidad')
        self.assertLess(leg['nota'], 10)                 # gana la nota más baja: la automática
        r = puntuar({'hallazgos': []}, ev)
        self.assertTrue(r['cumple'])
        self.assertEqual(r['total'], 100.0)


class TestGeneradores(unittest.TestCase):
    def _sin_errores(self, ruta_pptx, perfil):
        from lint_pptx import revisar
        r = revisar(ruta_pptx, perfil)
        self.assertEqual(r['errores'], 0, r['hallazgos'])

    def test_dashboards_de_ejemplo(self):
        import dashboard
        from marca import cargar
        for nombre in ('aurora_comercial', 'bosque_capacitacion', 'norte_proyectos'):
            spec = ruta('dashboards', 'ejemplos', nombre + '.json')
            out, usadas, _ = dashboard.construir(spec, TMP)
            self.assertTrue(os.path.exists(out))
            with open(spec, encoding='utf-8') as f:
                self._sin_errores(out, cargar(json.load(f)['perfil']))

    def test_presentaciones_de_ejemplo(self):
        import presentacion
        for nombre in ('aurora_ejecutiva', 'norte_financiera'):
            out, avisos, perfil = presentacion.construir(ruta('presentaciones', 'ejemplos', nombre + '.json'), TMP)
            self._sin_errores(out, perfil)

    def test_generadores_sin_fuentes_de_office(self):
        """En Linux y macOS sin Office el kit estima anchos (más conservador): nada debe desbordarse igual."""
        import dashboard
        import graficas
        import presentacion
        from marca import cargar
        original = graficas._buscar_archivo_fuente
        graficas._buscar_archivo_fuente = lambda archivo: None
        graficas._CACHE_FUENTES.clear()
        try:
            for nombre in ('aurora_comercial', 'bosque_capacitacion', 'norte_proyectos'):
                spec = ruta('dashboards', 'ejemplos', nombre + '.json')
                out, _, _ = dashboard.construir(spec, TMP)
                with open(spec, encoding='utf-8') as f:
                    self._sin_errores(out, cargar(json.load(f)['perfil']))
            for nombre in ('aurora_ejecutiva', 'norte_financiera'):
                out, _, perfil = presentacion.construir(ruta('presentaciones', 'ejemplos', nombre + '.json'), TMP)
                self._sin_errores(out, perfil)
        finally:
            graficas._buscar_archivo_fuente = original
            graficas._CACHE_FUENTES.clear()

    def test_dashboard_interactivo_y_demasiados_kpi(self):
        import dashboard
        with open(ruta('dashboards', 'ejemplos', 'aurora_comercial.json'), encoding='utf-8') as f:
            base = json.load(f)
        for cambio in ({'tipo': 'interactivo'}, {'kpis': ['ventas', 'pedidos', 'ticket', 'a_tiempo', 'reclamos']}):
            spec = dict(base, **cambio)
            spec['datos'] = ruta('datos', 'ejemplos', 'aurora.json')
            p = os.path.join(TMP, 'spec_mala.json')
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(spec, f)
            with self.assertRaises(SystemExit):
                dashboard.construir(p, TMP)


class TestMotor(unittest.TestCase):
    def test_motor_importa_y_lista(self):
        r = subprocess.run([sys.executable, ruta('motor', 'scripts', 'reporte.py'), 'clientes'], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_render_declara_motores(self):
        from rm import render
        self.assertIsInstance(render.motores_disponibles(), list)


if __name__ == '__main__':
    unittest.main()
