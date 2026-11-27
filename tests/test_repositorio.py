# -*- coding: utf-8 -*-
"""Privacidad del repositorio e instalación con `npx skills` (esta última solo con CANALETTO_PRUEBA_NPX=1)."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from _comun import REPO


class TestPrivacidad(unittest.TestCase):
    def test_escaneo(self):
        if os.environ.get('CANALETTO_SKILL'):
            self.skipTest('el escaneo es del repositorio, no de una copia')
        sys.path.insert(0, os.path.join(REPO, 'scripts'))
        import escanear_privacidad
        self.assertEqual(escanear_privacidad.arbol(), [])

    def test_no_hay_datos_de_clientes(self):
        if os.environ.get('CANALETTO_SKILL'):
            self.skipTest('la carpeta de trabajo sí tiene clientes; esto se prueba en el repositorio')
        base = os.path.join(REPO, 'skills', 'reportes-plataforma')
        if not os.path.isdir(base):
            self.skipTest('sin repositorio')
        clientes = [f for f in os.listdir(os.path.join(base, 'motor', 'clientes')) if f.endswith('.json')]
        self.assertEqual(clientes, [], 'configuraciones de clientes reales en el repositorio')
        self.assertFalse(os.path.isdir(os.path.join(REPO, 'marcas')))


@unittest.skipUnless(os.environ.get('CANALETTO_PRUEBA_NPX') == '1' and shutil.which('npx'),
                     'prueba de instalación: CANALETTO_PRUEBA_NPX=1 y Node.js')
class TestInstalacion(unittest.TestCase):
    def test_npx_skills_lista_e_instala(self):
        npx = shutil.which('npx')
        destino = tempfile.mkdtemp(prefix='canaletto_npx_')
        r = subprocess.run([npx, '--yes', 'skills', 'add', REPO, '--list'], capture_output=True, text=True, cwd=destino,
                           encoding='utf-8', errors='replace', timeout=300)
        self.assertIn('reportes-plataforma', r.stdout + r.stderr)
        r = subprocess.run([npx, '--yes', 'skills', 'add', REPO, '--skill', 'reportes-plataforma', '-a', 'claude-code', '-y'],
                           capture_output=True, text=True, cwd=destino, encoding='utf-8', errors='replace', timeout=300)
        instalada = os.path.join(destino, '.claude', 'skills', 'reportes-plataforma')
        self.assertTrue(os.path.isfile(os.path.join(instalada, 'SKILL.md')), r.stdout + r.stderr)
        for p in ('graficas/scripts/graficas.py', 'schemas/marca.schema.json', 'nucleo/tokens/demo_aurora.json'):
            self.assertTrue(os.path.exists(os.path.join(instalada, *p.split('/'))), p)
        # los scripts corren desde la copia instalada (rutas relativas resueltas)
        r = subprocess.run([sys.executable, os.path.join(instalada, 'graficas', 'scripts', 'selector.py'), 'comparacion',
                            '--categorias', '8'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('barras', r.stdout)


if __name__ == '__main__':
    unittest.main()
