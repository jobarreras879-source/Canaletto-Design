# -*- coding: utf-8 -*-
"""Perfiles de marca (design tokens): cargar, validar y convertir en paleta, gráficas y formatos.

    python nucleo/scripts/marca.py listar
    python nucleo/scripts/marca.py validar demo_aurora           # o una ruta a un .json
    python nucleo/scripts/marca.py validar <proyecto>/marcas/cliente.json

    from marca import cargar, graficas_de, formatos_de
    perfil = cargar('demo_aurora')
    g = graficas_de(perfil)              # Graficas con la paleta y las fuentes del perfil
    f = formatos_de(perfil)              # f['num'], f['pct'], f['moneda'], f['moneda_compacta']

Dónde se buscan los perfiles, en orden:
  1. una ruta a un archivo .json;
  2. <proyecto>/marcas/<id>.json (perfiles reales de clientes: privados, nunca van al repositorio);
  3. nucleo/tokens/<id>.json (perfil base y perfiles ficticios de demostración).
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(AQUI, '..', '..'))
TOKENS = os.path.join(SKILL, 'nucleo', 'tokens')
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(SKILL, 'graficas', 'scripts'))

import esquemas  # noqa: E402

# Fuentes que vienen con Windows u Office (los decks se abren en equipos del cliente sin fuentes extra).
FUENTES_OFFICE = {'segoe ui', 'segoe ui semibold', 'segoe ui light', 'segoe ui semilight', 'segoe ui black', 'segoe ui bold',
                  'calibri', 'calibri light', 'arial', 'arial black', 'tahoma', 'verdana', 'trebuchet ms', 'georgia',
                  'century gothic', 'franklin gothic medium', 'franklin gothic book', 'consolas', 'cambria', 'candara',
                  'corbel', 'constantia', 'aptos', 'aptos display', 'garamond', 'book antiqua', 'gill sans mt', 'rockwell'}

DEFECTOS = {
    'tipografia': {'titulos': 'Segoe UI Semibold', 'texto': 'Segoe UI', 'cifras': 'Segoe UI Semibold',
                   'escala': {'portada': 34, 'titulo': 20, 'subtitulo': 13, 'texto': 11, 'rotulo': 9, 'nota': 8, 'cifra': 30},
                   'tracking_grande': -2},
    'espaciado': {'unidad': 0.08, 'margen': 0.45, 'margen_superior': 0.3, 'pie_y': 5.27, 'columnas': 12, 'medianil': 0.2},
    'forma': {'radio': 0.06, 'borde': 0, 'sombra': 'ninguna'},
    'graficas': {'pista': True, 'grosor_linea': 2.0, 'preferidas': [], 'evitar': []},
    'logo': {'archivo': None, 'pastilla': None},
    'formato': {'locale': 'es-MX', 'moneda': 'MXN'},
    'lienzo': {'ancho': 10, 'alto': 5.625},
}


def _raiz_proyecto():
    try:
        sys.path.insert(0, os.path.join(SKILL, 'motor', 'scripts'))
        from rm.config import RAIZ
        return RAIZ
    except Exception:
        return os.getcwd()


def ruta_de(nombre):
    if nombre.endswith('.json') and os.path.exists(nombre):
        return os.path.abspath(nombre)
    for carpeta in (os.path.join(_raiz_proyecto(), 'marcas'), TOKENS):
        r = os.path.join(carpeta, nombre + '.json')
        if os.path.exists(r):
            return r
    raise SystemExit('No encontré el perfil de marca "%s". Perfiles disponibles: %s' % (nombre, ', '.join(listar())))


def listar():
    out = []
    for carpeta in (os.path.join(_raiz_proyecto(), 'marcas'), TOKENS):
        if os.path.isdir(carpeta):
            out += [f[:-5] for f in sorted(os.listdir(carpeta)) if f.endswith('.json')]
    return out


def _completar(perfil):
    """Rellena con los valores por defecto lo que el perfil no define (sin tocar lo que sí define)."""
    out = dict(perfil)
    for clave, defecto in DEFECTOS.items():
        actual = dict(defecto)
        actual.update(out.get(clave) or {})
        if clave == 'tipografia':
            esc = dict(defecto['escala'])
            esc.update((out.get(clave) or {}).get('escala') or {})
            actual['escala'] = esc
        out[clave] = actual
    c = dict(out['color'])
    for k in ('acento', 'fondo', 'superficie', 'tinta', 'positivo', 'negativo'):
        c.setdefault(k, 'FFFFFF' if k == 'fondo' else None)
    c.setdefault('extra', [])
    for k, v in list(c.items()):
        if isinstance(v, str):
            c[k] = v.lstrip('#').upper()
    c['extra'] = [v.lstrip('#').upper() for v in c['extra']]
    out['color'] = c
    return out


def cargar(nombre, validar_esquema=True):
    """Carga y completa un perfil. Si no cumple el esquema, se detiene con la lista de errores."""
    ruta = ruta_de(nombre)
    with open(ruta, encoding='utf-8') as f:
        perfil = json.load(f)
    if validar_esquema:
        errores, _ = esquemas.validar(perfil, 'marca')
        if errores:
            raise SystemExit('El perfil %s no cumple schemas/marca.schema.json:\n  ' % ruta + '\n  '.join(errores))
    perfil = _completar(perfil)
    perfil['_ruta'] = ruta
    return perfil


def paleta_de(perfil):
    from graficas import paleta
    c = perfil['color']
    return paleta(c['primario'], acento=c.get('acento'), fondo=c.get('fondo') or 'FFFFFF', tinta=c.get('tinta'),
                  extra=c.get('extra') or (), positivo=c.get('positivo'), negativo=c.get('negativo'))


def graficas_de(perfil):
    from graficas import Graficas
    t = perfil['tipografia']
    idioma = (perfil['formato'].get('locale') or 'es-MX').split('-')[0]
    return Graficas(paleta_de(perfil), fuente=t.get('texto') or 'Segoe UI', fuente_cifras=t.get('cifras') or t.get('texto'),
                    idioma=idioma)


def formatos_de(perfil):
    from graficas import formatos
    return formatos(perfil['formato'].get('locale', 'es-MX'), perfil['formato'].get('moneda', 'MXN'))


def revisar(perfil):
    """Revisión de diseño del perfil (además del esquema): contraste, fuentes y lienzo.
    Devuelve (errores, avisos). Los errores impiden un entregable legible; los avisos piden una decisión."""
    from graficas import contraste, oklab
    errores, avisos = [], []
    p = paleta_de(perfil)
    c = perfil['color']
    fondo = p['fondo']
    if contraste(p['tinta'], fondo) < 4.5:
        errores.append('La tinta %s sobre el fondo %s tiene contraste %.1f:1 (mínimo 4.5:1).' % (p['tinta'], fondo, contraste(p['tinta'], fondo)))
    for nombre in ('primario', 'acento'):
        col = c.get(nombre)
        if col and contraste(col, fondo) < 3.0:
            avisos.append('El %s %s contra el fondo tiene %.1f:1 (WCAG 1.4.11 pide 3:1 para gráficos). Usa un paso más '
                          'oscuro del mismo tono para barras y líneas, o rótulos visibles en cada marca.' % (nombre, col, contraste(col, fondo)))
    if c.get('acento'):
        l1, a1, b1 = oklab(c['primario'])
        l2, a2, b2 = oklab(c['acento'])
        de = ((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2) ** 0.5 * 100
        if de < 15:                                       # piso de visión normal de dataviz (ΔE OKLab × 100)
            avisos.append('Primario y acento están a ΔE %.0f (mínimo 15): se confunden. Corre validate_palette.js de dataviz.' % de)
    t = perfil['tipografia']
    for rol in ('titulos', 'texto', 'cifras'):
        f = t.get(rol)
        if f and f.lower() not in FUENTES_OFFICE:
            avisos.append('La fuente "%s" (%s) no viene con Windows ni Office: en el equipo del cliente se sustituye. '
                          'Usa la equivalente de sistema_visual.md.' % (f, rol))
    esc = t['escala']
    if esc.get('nota', 8) < 7.5 or esc.get('rotulo', 9) < 8:
        avisos.append('Notas o rótulos por debajo de 8 pt se vuelven ilegibles proyectados.')
    lz = perfil['lienzo']
    if abs(lz['ancho'] / lz['alto'] - 16 / 9) > 0.01:
        avisos.append('El lienzo no es 16:9; el kit y las composiciones están medidos para 10 × 5.625 in.')
    if perfil['logo'].get('archivo'):
        logo = os.path.join(os.path.dirname(perfil['_ruta']), perfil['logo']['archivo'])
        if not os.path.exists(logo):
            errores.append('No existe el logo %s.' % logo)
    return errores, avisos


def main():
    import argparse
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass
    ap = argparse.ArgumentParser(description='Perfiles de marca de Canaletto')
    sub = ap.add_subparsers(dest='accion', required=True)
    sub.add_parser('listar')
    v = sub.add_parser('validar')
    v.add_argument('perfil')
    a = ap.parse_args()
    if a.accion == 'listar':
        for n in listar():
            print(n)
        return
    perfil_crudo = json.load(open(ruta_de(a.perfil), encoding='utf-8'))
    errores, motor = esquemas.validar(perfil_crudo, 'marca')
    print('Esquema (%s): %s' % (motor, 'válido' if not errores else '%d errores' % len(errores)))
    for e in errores:
        print('  ✗', e)
    if errores:
        sys.exit(1)
    err, av = revisar(cargar(a.perfil))
    for e in err:
        print('  ✗', e)
    for x in av:
        print('  !', x)
    if not err and not av:
        print('  Sin problemas de contraste, fuentes ni lienzo.')
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
