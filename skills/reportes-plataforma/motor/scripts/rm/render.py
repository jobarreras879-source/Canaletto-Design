# -*- coding: utf-8 -*-
"""Exporta las diapositivas a PNG con el PowerPoint instalado (para la revision visual)."""
import glob
import os
import subprocess
import time

from PIL import Image


def exportar_png(pptx, carpeta, ancho=1600):
    os.makedirs(carpeta, exist_ok=True)
    for f in glob.glob(os.path.join(carpeta, 'diapositiva_*.png')):
        os.remove(f)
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
        raise SystemExit('No pude exportar con PowerPoint:\n' + (r.stderr or r.stdout))
    return sorted(glob.glob(os.path.join(carpeta, 'diapositiva_*.png')))


def hoja_contactos(pngs, salida, columnas=3, ancho=640):
    """Todas las diapositivas en una sola imagen para una primera pasada rapida."""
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
