# -*- coding: utf-8 -*-
"""Exporta las diapositivas a PNG para la revisión visual.

Dos motores:
  - powerpoint: el PowerPoint instalado, por COM (solo Windows). Es el render más fiel.
  - libreoffice: `soffice --headless` convierte a PDF y PyMuPDF (o `pdftoppm`) lo pasa a PNG. Sirve en
    Windows, macOS y Linux; las fuentes que no tenga el sistema se sustituyen, así que el render es
    aproximado: úsalo para revisar composición, no para juzgar tracking fino.
Por defecto (`auto`) intenta PowerPoint en Windows y, si falla o no es Windows, LibreOffice. La variable
CANALETTO_RENDER (powerpoint | libreoffice) fija uno.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

from PIL import Image


def _limpiar(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    for f in glob.glob(os.path.join(carpeta, 'diapositiva_*.png')):
        os.remove(f)


def _con_powerpoint(pptx, carpeta, ancho):
    alto = int(ancho * 9 / 16)
    ps = r'''
$ErrorActionPreference = "Stop"
$yaAbierto = Get-Process POWERPNT -ErrorAction SilentlyContinue
$ppt = New-Object -ComObject PowerPoint.Application
$p = $ppt.Presentations.Open("{pptx}", $true, $false, $false)
$i = 1
foreach ($s in $p.Slides) {{
  $s.Export(("{dir}\diapositiva_{{0:D2}}.png" -f $i), "PNG", {w}, {h})
  $i++
}}
$p.Close()
if (-not $yaAbierto) {{ $ppt.Quit() }}
'''.format(pptx=os.path.abspath(pptx), dir=os.path.abspath(carpeta), w=ancho, h=alto)
    r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr or r.stdout)


def _soffice():
    for n in ('soffice', 'libreoffice'):
        r = shutil.which(n)
        if r:
            return r
    for r in (r'C:\Program Files\LibreOffice\program\soffice.exe',
              '/Applications/LibreOffice.app/Contents/MacOS/soffice'):
        if os.path.exists(r):
            return r
    return None


def _con_libreoffice(pptx, carpeta, ancho):
    soffice = _soffice()
    if not soffice:
        raise RuntimeError('LibreOffice no está instalado (soffice no está en el PATH).')
    tmp = tempfile.mkdtemp(prefix='canaletto_render_')
    try:
        r = subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', tmp, os.path.abspath(pptx)],
                           capture_output=True, text=True, timeout=300)
        pdfs = glob.glob(os.path.join(tmp, '*.pdf'))
        if r.returncode != 0 or not pdfs:
            raise RuntimeError('LibreOffice no pudo convertir a PDF: ' + (r.stderr or r.stdout)[:300])
        try:
            import pymupdf as fitz
        except ImportError:
            try:
                import fitz
            except ImportError:
                fitz = None
        if fitz is not None:
            doc = fitz.open(pdfs[0])
            for i, pag in enumerate(doc, start=1):
                zoom = ancho / pag.rect.width
                pag.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(os.path.join(carpeta, 'diapositiva_%02d.png' % i))
            doc.close()
        elif shutil.which('pdftoppm'):
            subprocess.run(['pdftoppm', '-png', '-scale-to-x', str(ancho), '-scale-to-y', '-1', pdfs[0],
                            os.path.join(tmp, 'p')], check=True)
            for i, f in enumerate(sorted(glob.glob(os.path.join(tmp, 'p*.png'))), start=1):
                shutil.move(f, os.path.join(carpeta, 'diapositiva_%02d.png' % i))
        else:
            raise RuntimeError('Falta PyMuPDF (pip install pymupdf) o pdftoppm para pasar el PDF a PNG.')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def motores_disponibles():
    """Qué motores de render hay en este equipo (para documentar y para las pruebas)."""
    out = []
    if sys.platform == 'win32' and shutil.which('powershell'):
        out.append('powerpoint')       # el COM solo se confirma al usarlo
    if _soffice():
        out.append('libreoffice')
    return out


def exportar_png(pptx, carpeta, ancho=1600, motor=None):
    """Exporta cada diapositiva a <carpeta>/diapositiva_NN.png y devuelve la lista ordenada."""
    _limpiar(carpeta)
    motor = (motor or os.environ.get('CANALETTO_RENDER') or 'auto').lower()
    orden = {'auto': ['powerpoint', 'libreoffice'] if sys.platform == 'win32' else ['libreoffice'],
             'powerpoint': ['powerpoint'], 'libreoffice': ['libreoffice']}.get(motor)
    if orden is None:
        raise SystemExit('Motor de render desconocido: %s (usa powerpoint o libreoffice)' % motor)
    errores = []
    for m in orden:
        try:
            (_con_powerpoint if m == 'powerpoint' else _con_libreoffice)(pptx, carpeta, ancho)
            pngs = sorted(glob.glob(os.path.join(carpeta, 'diapositiva_*.png')))
            if pngs:
                return pngs
            errores.append('%s: no generó imágenes' % m)
        except Exception as e:          # se intenta el siguiente motor
            errores.append('%s: %s' % (m, str(e).strip()[:300]))
    raise SystemExit('No pude exportar las diapositivas a PNG.\n  ' + '\n  '.join(errores) +
                     '\nEn Windows instala PowerPoint; en macOS o Linux, LibreOffice y PyMuPDF.')


def hoja_contactos(pngs, salida, columnas=3, ancho=640):
    """Todas las diapositivas en una sola imagen para una primera pasada rápida."""
    if not pngs:
        return None
    alto = int(ancho * 9 / 16)
    filas = (len(pngs) + columnas - 1) // columnas
    sep = 16
    img = Image.new('RGB', (columnas * (ancho + sep) + sep, filas * (alto + sep) + sep), (205, 205, 205))
    for k, p in enumerate(pngs):
        t = Image.open(p).convert('RGB').resize((ancho, alto), Image.LANCZOS)
        img.paste(t, (sep + (k % columnas) * (ancho + sep), sep + (k // columnas) * (alto + sep)))
    for intento in range(4):           # en Windows el antivirus a veces bloquea el archivo un instante
        try:
            img.save(salida)
            return salida
        except OSError:
            time.sleep(0.6)
    alterno = salida.replace('.png', '_%d.png' % int(time.time()))
    img.save(alterno)
    return alterno
