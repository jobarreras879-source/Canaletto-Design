# -*- coding: utf-8 -*-
"""Validez de todos los JSON, de los esquemas y del catálogo de gráficas."""
import glob
import json
import os
import unittest

from _comun import SKILL, ruta


class TestJson(unittest.TestCase):
    def test_todos_los_json_se_leen(self):
        for p in glob.glob(os.path.join(SKILL, '**', '*.json'), recursive=True):
            with open(p, encoding='utf-8') as f:
                json.load(f)

    def test_esquemas_validos(self):
        import jsonschema
        for p in glob.glob(ruta('schemas', '*.schema.json')):
            with open(p, encoding='utf-8') as f:
                jsonschema.Draft202012Validator.check_schema(json.load(f))

    def _validar(self, patron, esquema):
        import esquemas
        archivos = glob.glob(ruta(*patron.split('/')))
        self.assertTrue(archivos, 'no hay archivos para ' + patron)
        for p in archivos:
            with open(p, encoding='utf-8') as f:
                errores, motor = esquemas.validar(json.load(f), esquema)
            self.assertEqual(errores, [], '%s: %s' % (os.path.basename(p), errores))
            self.assertEqual(motor, 'jsonschema')

    def test_perfiles_de_marca(self):
        self._validar('nucleo/tokens/*.json', 'marca')

    def test_datasets_de_ejemplo(self):
        self._validar('datos/ejemplos/*.json', 'datos')

    def test_especificaciones_de_dashboard(self):
        self._validar('dashboards/ejemplos/*.json', 'dashboard')

    def test_especificaciones_de_presentacion(self):
        self._validar('presentaciones/ejemplos/*.json', 'presentacion')

    def test_perfiles_de_demo_son_ficticios(self):
        for p in glob.glob(ruta('nucleo', 'tokens', 'demo_*.json')):
            with open(p, encoding='utf-8') as f:
                self.assertTrue(json.load(f).get('ficticio'), p)


class TestCatalogo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ruta('graficas', 'catalogo.json'), encoding='utf-8') as f:
            cls.cat = json.load(f)

    def test_152_disenos_con_metadatos(self):
        g = self.cat['graficas']
        self.assertEqual(len(g), 152)
        claves = {'id', 'nombre', 'categoria', 'descripcion', 'casos_uso', 'datos', 'categorias_recomendadas', 'formatos',
                  'accesibilidad', 'ejemplo', 'estado', 'funcion_pptx', 'voto', 'limitaciones'}
        for d in g:
            self.assertTrue(claves <= set(d), d['id'])
            self.assertIn(d['categoria'], self.cat['categorias'])
            self.assertIn(d['estado'], self.cat['estados'])
        self.assertEqual(len({d['id'] for d in g}), 152)

    def test_implementadas_existen_en_el_kit(self):
        from graficas import Graficas
        for d in self.cat['graficas']:
            if d['estado'] in ('implementada', 'equivalente', 'parcial'):
                self.assertTrue(hasattr(Graficas, d['funcion_pptx']), '%s -> %s' % (d['id'], d['funcion_pptx']))
            if d['estado'] == 'implementada':
                self.assertTrue(d['ejemplo'], d['id'])

    def test_rechazadas(self):
        rech = [d for d in self.cat['graficas'] if d['voto'] == 'no']
        self.assertEqual(len(rech), 10)
        for d in rech:
            self.assertEqual(d['estado'], 'rechazada')
            self.assertIsNone(d['funcion_pptx'])

    def test_catalogo_al_dia(self):
        """El JSON coincide con lo que genera construir_catalogo.py (nadie lo editó a mano)."""
        import construir_catalogo
        self.assertEqual(construir_catalogo.construir()['graficas'], self.cat['graficas'])


if __name__ == '__main__':
    unittest.main()
