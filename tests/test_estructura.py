# -*- coding: utf-8 -*-
"""SKILL.md, estructura instalable con `npx skills` y referencias entre archivos."""
import glob
import os
import re
import unittest

from _comun import REPO, SKILL, frontmatter, ruta


class TestSkillMd(unittest.TestCase):
    def setUp(self):
        with open(ruta('SKILL.md'), encoding='utf-8') as f:
            self.texto = f.read()
        self.fm, self.cuerpo = frontmatter(self.texto)

    def test_nombre(self):
        n = self.fm['name']
        self.assertRegex(n, r'^[a-z0-9]+(-[a-z0-9]+)*$')
        self.assertLessEqual(len(n), 64)
        self.assertEqual(n, os.path.basename(SKILL), 'el nombre debe coincidir con la carpeta')

    def test_descripcion(self):
        d = self.fm['description']
        self.assertTrue(0 < len(d) <= 1024, len(d))
        self.assertNotIn(': ', d, 'un ": " rompe el YAML sin comillas')
        self.assertNotRegex(d, r'[<>]')

    def test_compatibilidad_y_version(self):
        self.assertLessEqual(len(self.fm.get('compatibility', '')), 500)
        self.assertRegex(self.fm['metadata']['version'], r'^\d+\.\d+\.\d+$')

    def test_cuerpo_compacto(self):
        self.assertLess(self.cuerpo.count('\n'), 500, 'SKILL.md debe quedar por debajo de 500 líneas')

    def test_rutas_de_la_tabla_existen(self):
        for p in re.findall(r'`([a-z_]+/[A-Za-z0-9_./-]+\.(?:md|py|json))', self.cuerpo):
            self.assertTrue(os.path.exists(ruta(p)), 'SKILL.md nombra %s y no existe' % p)


class TestInstalable(unittest.TestCase):
    def test_un_solo_skill_md(self):
        """El instalador toma cada SKILL.md como una skill: dentro de la skill no puede haber otros."""
        encontrados = [p for p in glob.glob(os.path.join(SKILL, '**', 'SKILL.md'), recursive=True)]
        self.assertEqual([os.path.relpath(p, SKILL) for p in encontrados], ['SKILL.md'])

    def test_carpeta_de_skills_en_el_repo(self):
        if os.environ.get('CANALETTO_SKILL'):
            self.skipTest('probando una copia fuera del repositorio')
        self.assertTrue(os.path.isfile(os.path.join(REPO, 'skills', 'reportes-plataforma', 'SKILL.md')))


class TestReferencias(unittest.TestCase):
    """Cada ruta entre comillas invertidas en las guías propias existe (las de terceros se omiten)."""
    PROPIAS = ('nucleo', 'graficas', 'dashboards', 'presentaciones', 'revision', 'datos', 'integraciones', 'marca', 'motor')

    def test_rutas_en_guias(self):
        faltan = []
        for md in glob.glob(os.path.join(SKILL, '**', '*.md'), recursive=True):
            rel = os.path.relpath(md, SKILL).replace('\\', '/')
            if not (rel == 'SKILL.md' or rel.split('/')[0] in self.PROPIAS):
                continue
            with open(md, encoding='utf-8') as f:
                t = f.read()
            for p in re.findall(r'`((?:%s)/[A-Za-z0-9_./-]+\.(?:md|py|json|html))`' % '|'.join(self.PROPIAS), t):
                if '<' in p or '*' in p:
                    continue
                if not os.path.exists(ruta(p)):
                    faltan.append('%s -> %s' % (rel, p))
        # los ejemplos y temas de clientes no viajan al repositorio público
        faltan = [f for f in faltan if not re.search(r'motor/temas/|marca/ejemplos/|motor/clientes/[a-z]+\.json', f)]
        self.assertEqual(faltan, [])


if __name__ == '__main__':
    unittest.main()
