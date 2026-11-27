# -*- coding: utf-8 -*-
"""Reporte mensual TalentLMS -- motor unico para todos los clientes.

Uso:
  python reporte.py clientes
  python reporte.py datos    <cliente> <mes> [--registrados N]   # calcula y muestra alertas
  python reporte.py generar  <cliente> <mes> [--registrados N] [--sobrescribir] [--borrador] [--salida DIR] [--hallazgos JSON]
  --registrados N: usuarios registrados que da el usuario desde su panel; manda sobre "Visión general".
  python reporte.py revisar  <cliente> <mes> [--salida DIR]  # PNG de cada diapositiva
  python reporte.py iconos   [--salida DIR]                   # hoja con todos los iconos

<mes>: 'agosto', 'agosto 2026', '2026-08' u '8'. <cliente>: id, nombre o carpeta (cliente_a, Cliente C, "Grupo Cliente C"...).

Flujo: datos -> (Claude escribe hallazgos_<mes>.json en la carpeta del mes) -> generar -> revisar.
"""
import argparse
import glob
import json
import os
import runpy
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from rm import config, deck, entradas, excel, metricas, recursos, render  # noqa: E402
from rm.util import hm, mes_nombre, num, parse_mes, pct  # noqa: E402


def _preparar(args):
    cfg = config.cargar(args.cliente)
    anio, mes = parse_mes(args.mes)
    cc = config.carpeta_cliente(cfg)
    carpeta = entradas.carpeta_mes(cc, mes)
    if not carpeta:
        raise SystemExit('No existe la carpeta del mes: %s\\%s (crea la carpeta y pon ahi los exportes).'
                         % (cc, mes_nombre(mes).capitalize()))
    return cfg, anio, mes, cc, carpeta


def _calcular(cfg, anio, mes, cc, carpeta, registrados=None):
    return metricas.calcular(cfg, anio, mes, carpeta, cc, config.dominios_de_otros(cfg),
                             registrados_panel=registrados)


def _dir_trabajo(carpeta):
    d = os.path.join(carpeta, '_reporte')
    os.makedirs(d, exist_ok=True)
    return d


def _ruta_hallazgos(carpeta, mes):
    return os.path.join(carpeta, 'hallazgos_%s.json' % mes_nombre(mes))


def resumen_consola(d):
    A, P = d['actual'], d['anterior']
    print('=' * 72)
    print(' %s  ·  %s %d   (vs. %s)' % (d['nombre'].upper(), d['mes_nombre'], d['anio'], d['mes_ant_nombre']))
    print('=' * 72)
    print(' Fuentes:')
    for k, v in d['fuentes'].items():
        if isinstance(v, list):
            v = ', '.join(os.path.basename(x) for x in v) or '—'
        elif isinstance(v, str) and os.path.sep in v:
            v = os.path.basename(v)
        print('   %-22s %s' % (k, v))
    fila = '   %-30s %14s %14s'
    print(fila % ('', d['mes_ant_nombre'], d['mes_nombre']))
    for etq, a, b in [('Usuarios registrados', None, num(A['registrados']) if A['registrados'] is not None else '—'),
                      ('Usuarios activos (ingresaron)', P['activos'], A['activos']),
                      ('Usuarios nuevos', P['nuevos'], A['nuevos']),
                      ('Cursos finalizados', P['completados'], A['completados']),
                      ('Horas (finalizaciones)', P['horas'] and round(P['horas'], 2), round(A['horas'], 2)),
                      ('Horas por usuario activo', P['prom_horas_usuario'] and round(P['prom_horas_usuario'], 2),
                       A['prom_horas_usuario'] and round(A['prom_horas_usuario'], 2))]:
        print(fila % (etq, '—' if a is None else a, '—' if b is None else b))
    print('   Adopción: %s | inicios de sesión: %s | personas que finalizaron: %s | certificados: %s'
          % (pct(A['adopcion']), num(A['logins']), num(A['usuarios_que_finalizaron']), num(A['certificados'])))
    print('   En progreso al cierre: %s | sin iniciar: %s | horas a medias (fuera): %.1f'
          % (num(A['en_progreso']), num(A['no_iniciados']), A['horas_a_medias']))
    print('   Top cursos: ' + '; '.join('%s (%d)' % (c[:40], n) for c, n in d['top_cursos'][:3]))
    if d['alertas']:
        print(' ALERTAS:')
        for a in d['alertas']:
            print('   ! ' + a)


def cmd_datos(args):
    cfg, anio, mes, cc, carpeta = _preparar(args)
    d = _calcular(cfg, anio, mes, cc, carpeta, args.registrados)
    ruta = os.path.join(_dir_trabajo(args.salida or carpeta), 'datos_%d_%02d.json' % (anio, mes))
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1, default=str)
    resumen_consola(d)
    print('\n Datos completos: %s' % ruta)
    h = args.hallazgos or _ruta_hallazgos(carpeta, mes)
    print(' Hallazgos: %s  (%s)' % (h, 'ya existe' if os.path.exists(h) else 'FALTA escribirlo'))


def _elegir_plantilla(carpeta):
    cands = [p for p, _ in entradas.inventario(carpeta).get('plantilla', [])]
    cands.sort(key=lambda p: ('corregida' not in p.lower(), p))
    return cands[0] if cands else config.PLANTILLA_BASE


def _validador_pptx():
    pat = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'synced', '*', 'pptx', 'scripts',
                       'office', 'validate.py')
    r = glob.glob(pat)
    return r[0] if r else None


def cmd_generar(args):
    cfg, anio, mes, cc, carpeta = _preparar(args)
    if cfg.get('tema_pendiente') and not (args.generico or args.borrador):
        raise SystemExit('%s todavia no tiene su tema propio en la skill:\n  %s\n'
                         'Para este mes usa sus scripts del mes anterior, o genera un borrador con '
                         '--borrador para revisar solo los datos.' % (cfg['nombre'], cfg['tema_pendiente']))

    d = _calcular(cfg, anio, mes, cc, carpeta, args.registrados)
    hallazgos = None
    ruta_h = args.hallazgos or _ruta_hallazgos(carpeta, mes)
    if os.path.exists(ruta_h):
        with open(ruta_h, encoding='utf-8') as f:
            hallazgos = json.load(f)
        excel.validar_hallazgos(hallazgos.get('filas') or [])
    elif not args.borrador:
        raise SystemExit('Falta %s. Escribelo antes de generar (o usa --borrador para una version '
                         'sin hallazgos).' % ruta_h)

    destino = args.salida or carpeta
    os.makedirs(destino, exist_ok=True)
    out_xlsx = os.path.join(destino, config.nombre_salida(cfg, 'excel', anio, mes))
    out_pptx = os.path.join(destino, config.nombre_salida(cfg, 'pptx', anio, mes))
    if args.borrador:
        out_xlsx = out_xlsx.replace('.xlsx', '_BORRADOR.xlsx')
        out_pptx = out_pptx.replace('.pptx', '_BORRADOR.pptx')
    for p in (out_xlsx, out_pptx):
        if os.path.exists(p) and not args.sobrescribir:
            raise SystemExit('Ya existe %s. Usa --sobrescribir si quieres reemplazarlo.' % p)

    plantilla = _elegir_plantilla(carpeta)
    tema = os.path.join(config.SKILL, 'temas', cfg['id'] + '.py')
    try:
        excel.llenar(plantilla, out_xlsx, d, hallazgos)
        if os.path.exists(tema) and not args.generico:
            # Diseno propio del cliente (su linea de marca de meses anteriores)
            ctx = dict(xlsx=out_xlsx, out=out_pptx, mes=d['mes_nombre'], mes_ant=d['mes_ant_nombre'],
                       anio=d['anio'], licencia=cfg.get('licencia', ''), datos=d,
                       hallazgos=hallazgos or {}, cfg=cfg, carpeta=carpeta,
                       carpeta_ant=entradas.carpeta_mes(cc, d['mes_ant']),
                       recursos=os.path.join(config.SKILL, 'temas', 'recursos', cfg['id']))
            g = runpy.run_path(tema, init_globals={'CTX': ctx})
            n = g.get('N_GENERADAS', 0)
            diseno = 'tema propio (temas/%s.py)' % cfg['id']
        else:
            rec = os.path.join(config.GENERADOS, cfg['id'])
            _, n = deck.construir(cfg, d, hallazgos, rec, out_pptx)
            diseno = 'diseno generico de la skill'
    except PermissionError as e:
        raise SystemExit('No se pudo guardar (%s). ¿Esta abierto en Excel/PowerPoint? Cierralo y repite.' % e)

    resumen_consola(d)
    print('\n Plantilla usada: %s' % plantilla)
    print(' Excel:  %s' % out_xlsx)
    print(' PPTX:   %s  (%d diapositivas, %s)' % (out_pptx, n, diseno))
    val = _validador_pptx()
    if val:
        r = subprocess.run([sys.executable, val, out_pptx], capture_output=True, text=True)
        salida = (r.stdout + r.stderr).strip().splitlines()
        print(' Validacion del PPTX: %s' % ('OK' if r.returncode == 0 else 'REVISAR'))
        for linea in salida[-6:]:
            print('   ' + linea)
    else:
        print(' Validacion del PPTX: omitida (no se encontro el validador de la skill pptx)')


def cmd_revisar(args):
    cfg, anio, mes, cc, carpeta = _preparar(args)
    origen = args.salida or carpeta
    pptx = os.path.join(origen, config.nombre_salida(cfg, 'pptx', anio, mes))
    if not os.path.exists(pptx):
        borr = pptx.replace('.pptx', '_BORRADOR.pptx')
        pptx = borr if os.path.exists(borr) else pptx
    if not os.path.exists(pptx):
        raise SystemExit('No encuentro el PPTX generado: %s' % pptx)
    dest = os.path.join(_dir_trabajo(origen), 'revision')
    pngs = render.exportar_png(pptx, dest)
    hoja = render.hoja_contactos(pngs, os.path.join(dest, 'hoja_de_contactos.png'))
    print('Diapositivas exportadas (%d):' % len(pngs))
    for p in pngs:
        print('  ' + p)
    print('Hoja de contactos: ' + hoja)


def cmd_clientes(_):
    for c in config.todos():
        tema = 'tema propio' if os.path.exists(os.path.join(config.SKILL, 'temas', c['id'] + '.py')) else (
            'TEMA PENDIENTE' if c.get('tema_pendiente') else 'diseno generico')
        print('%-10s %-12s carpeta=%-10s dominio=%-22s licencia=%-11s %s' % (
            c['id'], c['nombre'], c['carpeta'], c.get('dominio') or '(sin confirmar)', c.get('licencia', ''), tema))


def cmd_iconos(args):
    dest = args.salida or config.GENERADOS
    os.makedirs(dest, exist_ok=True)
    print(recursos.hoja_de_iconos(os.path.join(dest, 'hoja_de_iconos.png')))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for nombre in ('datos', 'generar', 'revisar'):
        p = sub.add_parser(nombre)
        p.add_argument('cliente')
        p.add_argument('mes', nargs='+')
        p.add_argument('--salida', help='carpeta de salida (por defecto, la carpeta del mes)')
        p.add_argument('--hallazgos', help='ruta del hallazgos.json (por defecto, hallazgos_<mes>.json en la carpeta del mes)')
        if nombre in ('datos', 'generar'):
            p.add_argument('--registrados', type=int,
                           help='usuarios registrados del panel de TalentLMS (manda sobre Vision general)')
        if nombre == 'generar':
            p.add_argument('--sobrescribir', action='store_true')
            p.add_argument('--borrador', action='store_true')
            p.add_argument('--generico', action='store_true',
                           help='usar el diseno generico aunque el cliente tenga tema propio')
    sub.add_parser('clientes')
    p = sub.add_parser('iconos')
    p.add_argument('--salida')
    args = ap.parse_args()
    if hasattr(args, 'mes') and isinstance(args.mes, list):
        args.mes = ' '.join(args.mes)
    {'datos': cmd_datos, 'generar': cmd_generar, 'revisar': cmd_revisar,
     'clientes': cmd_clientes, 'iconos': cmd_iconos}[args.cmd](args)


if __name__ == '__main__':
    main()
