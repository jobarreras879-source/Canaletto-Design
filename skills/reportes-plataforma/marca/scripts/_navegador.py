# -*- coding: utf-8 -*-
"""Busca Chrome o Chromium en Windows, macOS y Linux (lo usan cosechar_web.py y preparar_marca.py).

Orden: variable CHROME, rutas conocidas de cada sistema y, al final, el PATH. Si no hay navegador, los
scripts siguen sin capturas ni conversión de SVG y lo avisan.
"""
import os
import shutil

_RUTAS = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
]
_NOMBRES = ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'msedge']


def buscar_chrome():
    """Ruta del navegador o None."""
    propia = os.environ.get('CHROME')
    if propia and os.path.exists(propia):
        return propia
    for r in _RUTAS:
        if r and os.path.exists(r):
            return r
    for n in _NOMBRES:
        r = shutil.which(n)
        if r:
            return r
    return None


def chrome_o_error():
    r = buscar_chrome()
    if not r:
        raise SystemExit('No encontré Chrome, Chromium ni Edge. Instálalo o indica la ruta en la variable CHROME.')
    return r
