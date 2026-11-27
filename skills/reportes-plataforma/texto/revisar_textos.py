# -*- coding: utf-8 -*-
"""Revisa con las reglas de humanizar-texto los textos que ve el cliente.

Acepta el hallazgos_<mes>.json de un reporte o un deck .pptx y marca los patrones de texto escrito por IA
que se pueden encontrar con reglas (guion largo, comillas curvas, "cabe destacar", conectores en serie...).
Lo que marca es para revisar a mano: "clave" o "fundamental" pueden estar bien en su contexto.

    python revisar_textos.py "<proyecto>\\Cliente A\\octubre\\hallazgos_octubre.json"
    python revisar_textos.py "<proyecto>\\Cliente A\\octubre\\Reporte_Cliente A_Octubre2026.pptx"

En el JSON revisa cada texto de `filas` y de `textos`; en el PPTX, el texto de cada forma por diapositiva.
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, 'humanizar-texto', 'scripts'))
from revisar import revisar  # noqa: E402  (reglas de la skill humanizar-texto)


def textos_json(ruta):
    with open(ruta, encoding='utf-8') as f:
        d = json.load(f)
    out = []
    for i, fila in enumerate(d.get('filas', []), 1):
        for campo in ('titulo', 'hallazgo', 'recomendacion', 'titulo_recomendacion'):
            if fila.get(campo):
                out.append(('S7 fila %d · %s' % (i, campo), fila[campo]))
        for j, par in enumerate(fila.get('cifras', []) + fila.get('cifras_recomendacion', [])):
            out.append(('S7 fila %d · cifra %d' % (i, j + 1), ' '.join(str(x) for x in par)))
    for clave, valor in (d.get('textos') or {}).items():
        if isinstance(valor, str):
            out.append(('textos · %s' % clave, valor))
        elif isinstance(valor, dict):
            for k, v in valor.items():
                if isinstance(v, str):
                    out.append(('textos · %s · %s' % (clave, k), v))
    return out


def textos_pptx(ruta):
    from pptx import Presentation
    out = []
    for n, s in enumerate(Presentation(ruta).slides, 1):
        def recorrer(formas):
            for sh in formas:
                if sh.shape_type == 6:          # grupo
                    recorrer(sh.shapes)
                elif sh.has_text_frame and sh.text_frame.text.strip():
                    out.append(('diapositiva %d' % n, sh.text_frame.text.strip()))
        recorrer(s.shapes)
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    ruta = sys.argv[1]
    textos = textos_pptx(ruta) if ruta.lower().endswith('.pptx') else textos_json(ruta)
    total = 0
    for donde, texto in textos:
        for _, etiqueta, frag in revisar(texto):
            total += 1
            print('%-32s [%s]  %s' % (donde, etiqueta, frag))
    print('\n%d avisos en %d textos.' % (total, len(textos)) if total else
          'Sin avisos en %d textos. Igual léelos: la regla de tres y el tono de anuncio no se detectan con reglas.' % len(textos))


if __name__ == '__main__':
    main()
