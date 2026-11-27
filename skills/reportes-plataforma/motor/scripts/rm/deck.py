# -*- coding: utf-8 -*-
"""Arma el PPTX del reporte mensual con la identidad de cada cliente.

Las cifras salen del mismo diccionario que llena el Excel (datos del mes), asi que el
deck y el Excel no pueden desincronizarse. Los textos de juicio (lecturas por seccion y
hallazgos) vienen de hallazgos.json, que redacta Claude despues de leer los datos; si
una lectura no viene, se usan lecturas automaticas puramente descriptivas.
"""
import os
import shutil
import tempfile

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Emu, Inches

from . import componentes as C
from . import recursos
from .util import hm, num, pct, mes_titulo, variacion


# ---------------------------------------------------------------------------
# Lecturas automaticas (solo describen; el juicio lo pone hallazgos.json)
# ---------------------------------------------------------------------------
def lecturas_auto(d):
    A, P, mes, ant = d['actual'], d['anterior'], d['mes_nombre'].lower(), d['mes_ant_nombre'].lower()
    L = {}
    act = []
    if A['adopcion'] is not None and A['adopcion'] > 1:
        act.append('Recambio de cohorte: ingresaron %s personas y hoy hay %s registradas, porque una '
                   'cohorte cerró y entró otra durante el mes.' % (num(A['activos']), num(A['registrados'])))
        if A['adopcion_cohorte'] is not None:
            act.append('De los %s usuarios nuevos, %s ya ingresaron (%s).'
                       % (num(A['nuevos_identificados']), num(A['nuevos_que_ingresaron']),
                          pct(A['adopcion_cohorte'])))
    elif A['registrados']:
        act.append('%s de %s usuarios registrados ingresaron al menos una vez en %s (%s).'
                   % (num(A['activos']), num(A['registrados']), mes, pct(A['adopcion'])))
    if A['activos']:
        act.append('Cada usuario activo inició sesión %.1f veces en promedio (%s inicios en total).'
                   % (A['logins'] / float(A['activos']), num(A['logins'])))
    if P['activos']:
        act.append('Usuarios activos frente a %s: %s → %s.' % (ant, num(P['activos']), num(A['activos'])))
    L['actividad'] = act

    pro = []
    tc = d['top_cursos']
    if tc and A['completados']:
        n3 = sum(n for _, n in tc[:3])
        pro.append('Los 3 cursos con más finalizaciones suman %s de %s (%.0f%%).'
                   % (num(n3), num(A['completados']), 100.0 * n3 / A['completados']))
    if A['usuarios_que_finalizaron']:
        pro.append('%s personas completaron al menos un curso: %.1f cursos por persona.'
                   % (num(A['usuarios_que_finalizaron']),
                      A['completados'] / float(A['usuarios_que_finalizaron'])))
    pro.append('Al cierre, %s inscripciones siguen sin iniciar y %s están a medias.'
               % (num(A['no_iniciados']), num(A['en_progreso'])))
    L['progreso'] = pro

    hor = ['Las horas se miden sobre las %s finalizaciones fechadas del mes, para poder '
           'comparar entre meses.' % num(A['completados'])]
    if d['horas_curso'] and A['horas']:
        c, h, _ = d['horas_curso'][0]
        hor.append('"%s" concentra %.1f h (%.0f%% del total).'
                   % (C.corta(c, 50), h, 100.0 * h / A['horas']))
    if A['horas_a_medias'] >= 1:
        hor.append('%.0f h de cursos a medias no se pueden fechar y quedan fuera.' % A['horas_a_medias'])
    L['horas'] = hor

    L['comparativo'] = ('%s se recalculó con la misma fuente y el mismo criterio que %s, así que '
                        'las variaciones comparan lo mismo.' % (d['mes_ant_nombre'], mes))
    cob = d['notas_cobertura']
    L['notas'] = ['Las notas cubren %s de las %s finalizaciones del mes; el resto son cursos sin examen.'
                  % (num(cob['actual']), num(cob['completados']))]
    con_nota = [n for n in d['notas'] if n['actual'] is not None and n['n_actual'] >= 3]
    if len(con_nota) >= 2:
        lo = min(con_nota, key=lambda n: n['actual'])
        hi = max(con_nota, key=lambda n: n['actual'])
        L['notas'].append('Nota más alta: "%s" (%.1f). Más baja: "%s" (%.1f).'
                          % (C.corta(hi['curso'], 40), hi['actual'], C.corta(lo['curso'], 40), lo['actual']))
    bajan = [n for n in d['notas'] if n['actual'] is not None and n['anterior'] is not None
             and n['actual'] - n['anterior'] < -0.05]
    if bajan:
        L['notas'].append('%d curso(s) bajaron su nota frente a %s.' % (len(bajan), ant))
    return L


# ---------------------------------------------------------------------------
class Deck:
    def __init__(self, cfg, d, hallazgos, carpeta_recursos):
        self.cfg, self.d, self.h = cfg, d, hallazgos or {}
        self.pal = C.Paleta(cfg['colores'])
        self.rec = carpeta_recursos
        self.prs = Presentation()
        self.prs.slide_width = Emu(12192000)
        self.prs.slide_height = Emu(6858000)
        auto = lecturas_auto(d)
        propias = self.h.get('lecturas') or {}
        self.lec = {k: propias.get(k) or v for k, v in auto.items()}
        self.mes = d['mes_nombre']
        self.periodo_ant = d['mes_ant_nombre'].lower()
        self.pie_txt = '%s  ·  Reporte mensual TalentLMS  ·  %s %d' % (cfg['nombre'], self.mes, d['anio'])

    # ------------------------------------------------------------ utilidades
    def _contenido(self, icono, kicker, titulo, clave=None):
        titulo = (self.h.get('titulares') or {}).get(clave) or titulo
        s = C.nueva(self.prs, self.pal.fondo)
        C.encabezado(s, self.pal, self.rec, icono, kicker, titulo)
        self._pies.append(s)
        return s

    def _ilustracion(self, variante):
        A = self.d['actual']
        ext = A['adopcion'] if A['adopcion'] is not None else (
            A['activos'] / float(A['activos'] + 1) if A['activos'] else 0.3)
        inn = (A['activos_que_finalizaron'] / float(A['activos'])) if A['activos'] else 0.2
        path = os.path.join(self._tmp, 'ilustracion_%s.png' % variante)
        recursos.ilustracion(path, self.pal.primario, self.pal.acento, min(ext, 1.0), min(inn, 1.0),
                             recursos._semilla(self.cfg['id'], self.d['anio'], self.d['mes'], variante),
                             variante=variante)
        return path

    # ------------------------------------------------------------ portada
    def portada(self):
        pal, A, d = self.pal, self.d['actual'], self.d
        s = C.nueva(self.prs, pal.primario)
        s.shapes.add_picture(self._ilustracion('portada'), Inches(C.ANCHO - 5.9), 0, Inches(5.9), Inches(7.5))
        m = self.cfg.get('marca', {})
        C.texto(s, 0.8, 1.05, 6.4, 0.3, 'REPORTE MENSUAL  ·  PLATAFORMA TALENTLMS', 12, True, pal.acento_sobre_p)
        C.texto(s, 0.8, 1.42, 6.6, 0.9, m.get('titulo') or self.cfg['nombre'], 44, True, pal.sobre_p,
                anchor=MSO_ANCHOR.MIDDLE)
        if m.get('subtitulo'):
            C.texto(s, 0.8, 2.34, 6.4, 0.4, m['subtitulo'], 17, False, pal.sobre_p2)
        C.texto(s, 0.8, 3.05, 6.4, 0.7, '%s %d' % (self.mes, d['anio']), 34, True, pal.acento_sobre_p)
        cifras = [(num(A['activos']), 'usuarios activos'),
                  (num(A['completados']), 'cursos finalizados'),
                  ('%s h' % num(A['horas']), 'de formación')]
        for i, (v, e) in enumerate(cifras):
            x = 0.8 + i * 2.1
            C.texto(s, x, 4.45, 2.0, 0.5, v, 24, True, pal.sobre_p)
            C.texto(s, x, 4.95, 2.0, 0.3, e, 11, False, pal.sobre_p2)
        C.texto(s, 0.8, 6.55, 6.4, 0.3, 'Licencia %s   ·   Periodo: 1 al %d de %s de %d'
                % (self.cfg.get('licencia', ''), _ultimo_dia(d['anio'], d['mes']), self.mes.lower(), d['anio']),
                11, False, pal.sobre_p2)

    # ------------------------------------------------------------ resumen
    def resumen(self):
        pal, A, v, per = self.pal, self.d['actual'], self.d['variaciones'], self.periodo_ant
        s = self._contenido('estrella', 'Resumen ejecutivo', 'Indicadores clave de %s' % self.mes.lower(), 'resumen')
        w, h, g = (C.ANCHO - 2 * C.MARGEN - 0.6) / 3, 2.45, 0.3
        reg = num(A['registrados']) if A['registrados'] is not None else '—'
        tiles = [
            dict(valor=reg, etiqueta='Usuarios registrados', icono='usuarios',
                 nota='Activos hoy en la plataforma' if A['registrados'] is not None else 'Completar desde el panel'),
            dict(valor=num(A['activos']), etiqueta='Ingresaron en el mes', icono='entrar', var=v['activos']),
            dict(valor=num(A['nuevos']), etiqueta='Usuarios nuevos', icono='usuario_nuevo', var=v['nuevos']),
            dict(valor=num(A['completados']), etiqueta='Cursos finalizados', icono='check', var=v['completados']),
            dict(valor=hm(A['horas']), etiqueta='Horas de formación', icono='reloj', var=v['horas']),
        ]
        if A['adopcion'] is not None and A['adopcion'] > 1 and A['adopcion_cohorte'] is not None:
            tiles.append(dict(valor=pct(A['adopcion_cohorte']), etiqueta='Adopción de la cohorte nueva',
                              icono='meta', medidor=A['adopcion_cohorte'],
                              nota='%s de %s usuarios nuevos ya ingresaron' % (
                                  num(A['nuevos_que_ingresaron']), num(A['nuevos_identificados']))))
        elif A['adopcion'] is not None and A['adopcion'] <= 1:
            tiles.append(dict(valor=pct(A['adopcion']), etiqueta='Tasa de adopción', icono='meta',
                              medidor=A['adopcion'], nota='%s de %s registrados ingresaron'
                              % (num(A['activos']), num(A['registrados']))))
        else:
            tiles.append(dict(valor=num(A['usuarios_que_finalizaron']), etiqueta='Personas que finalizaron',
                              icono='trofeo', nota='completaron al menos un curso'))
        for i, t in enumerate(tiles):
            x = C.MARGEN + (i % 3) * (w + g)
            y = 1.62 + (i // 3) * (h + 0.28)
            C.tile(s, pal, self.rec, x, y, w, h, periodo=per, **t)

    # ------------------------------------------------------------ actividad
    def actividad(self):
        pal, A = self.pal, self.d['actual']
        s = self._contenido('usuarios', 'Actividad de usuarios', 'Quién entró a la plataforma', 'actividad')
        C.panel(s, pal, self.rec, C.MARGEN, 1.62, 7.7, 5.2, 'Del registro a la finalización', 'grafica')
        recambio = A['adopcion'] is not None and A['adopcion'] > 1
        base = (A['activos'] if recambio else A['registrados']) or A['activos'] or 1
        filas = []
        if A['registrados'] and not recambio:
            filas.append(('Usuarios registrados', A['registrados']))
        filas += [('Ingresaron en el mes', A['activos']),
                  ('Completaron al menos un curso', A['usuarios_que_finalizaron'])]
        y = 2.6
        for etq, val in filas:
            C.barra_fila(s, pal, C.MARGEN + 0.35, y, 2.75, 2.75, val, base, etq, num(val))
            y += 0.78
        # cifras de apoyo
        y0 = 5.3
        C.caja(s, C.MARGEN + 0.35, y0 - 0.2, 7.0, 0.01, pal.borde, forma=MSO_SHAPE.RECTANGLE)
        apoyo = [(num(A['logins']), 'inicios de sesión'),
                 ('%.1f' % (A['logins'] / float(A['activos'])) if A['activos'] else '—', 'inicios por usuario'),
                 (num(A['nuevos']), 'usuarios nuevos'),
                 (num(A['certificados']), 'certificados emitidos')]
        for i, (v, e) in enumerate(apoyo):
            x = C.MARGEN + 0.35 + i * 1.78
            C.texto(s, x, y0 + 0.05, 1.7, 0.55, v, 26, True, pal.titulo)
            C.texto(s, x, y0 + 0.65, 1.7, 0.5, e, 11, False, pal.suave)
        C.lectura(s, pal, self.rec, 8.6, 1.62, C.ANCHO - C.MARGEN - 8.6, 5.2, self.lec['actividad'])

    # ------------------------------------------------------------ progreso
    def progreso(self):
        pal, A, v, per = self.pal, self.d['actual'], self.d['variaciones'], self.periodo_ant
        s = self._contenido('libro', 'Progreso en cursos', 'Qué se terminó en %s' % self.mes.lower(), 'progreso')
        w = (C.ANCHO - 2 * C.MARGEN - 0.9) / 4
        kpis = [(num(A['completados']), 'Finalizaciones del mes', v['completados']),
                (num(A['cursos_con_finalizacion']), 'Cursos con finalizaciones', None),
                (num(A['en_progreso']), 'En progreso al cierre', None),
                (num(A['no_iniciados']), 'Sin iniciar al cierre', None)]
        for i, (val, e, var) in enumerate(kpis):
            C.mini_tile(s, pal, C.MARGEN + i * (w + 0.3), 1.62, w, 1.25, val, e, var, per)
        C.panel(s, pal, self.rec, C.MARGEN, 3.12, 7.7, 3.7, 'Cursos con más finalizaciones', 'grafica')
        top = self.d['top_cursos'][:8]
        if top:
            C.grafica_barras(s, pal, C.MARGEN + 0.2, 3.62, 7.3, 3.1, [c for c, _ in top], [n for _, n in top])
        C.lectura(s, pal, self.rec, 8.6, 3.12, C.ANCHO - C.MARGEN - 8.6, 3.7, self.lec['progreso'])

    # ------------------------------------------------------------ tops
    def tops(self):
        pal, A = self.pal, self.d['actual']
        s = self._contenido('trofeo', 'Top usuarios y cursos', 'Quiénes y qué destacaron', 'tops')
        w = (C.ANCHO - 2 * C.MARGEN - 0.3) / 2
        for i, (titulo, ico, filas, pie_t) in enumerate([
                ('Usuarios con más cursos finalizados', 'usuarios',
                 [(C.nombre_propio(n), c) for n, c in self.d['top_usuarios']],
                 '%s personas completaron al menos un curso.' % num(A['usuarios_que_finalizaron'])),
                ('Cursos más completados', 'libro', self.d['top_cursos'],
                 'Finalizaciones repartidas en %s cursos.' % num(A['cursos_con_finalizacion']))]):
            x = C.MARGEN + i * (w + 0.3)
            C.panel(s, pal, self.rec, x, 1.62, w, 5.2, titulo, ico)
            C.ranking(s, pal, x + 0.35, 2.35, w - 0.7, filas)
            C.texto(s, x + 0.35, 6.42, w - 0.7, 0.3, pie_t, 10.5, False, pal.suave)

    # ------------------------------------------------------------ horas
    def horas(self):
        pal, A, v, per = self.pal, self.d['actual'], self.d['variaciones'], self.periodo_ant
        s = self._contenido('reloj', 'Horas de uso', 'Tiempo dedicado a la formación', 'horas')
        w = (C.ANCHO - 2 * C.MARGEN - 0.9) / 4
        min_ses = A['prom_horas_sesion'] * 60 if A['prom_horas_sesion'] is not None else None
        kpis = [(hm(A['horas']), 'Horas de formación', v['horas']),
                ('%.1f h' % A['prom_horas_usuario'] if A['prom_horas_usuario'] is not None else '—',
                 'Por usuario activo', v['prom_horas_usuario']),
                ('%.0f min' % min_ses if min_ses is not None else '—', 'Por inicio de sesión', None),
                (num(A['activos']), 'Usuarios activos', None)]
        for i, (val, e, var) in enumerate(kpis):
            C.mini_tile(s, pal, C.MARGEN + i * (w + 0.3), 1.62, w, 1.25, val, e, var, per)
        C.panel(s, pal, self.rec, C.MARGEN, 3.12, 7.7, 3.7, 'Horas por curso', 'grafica')
        top = self.d['horas_curso'][:8]
        if top:
            C.grafica_barras(s, pal, C.MARGEN + 0.2, 3.62, 7.3, 3.1, [c for c, _, _ in top],
                             [round(h, 1) for _, h, _ in top], formato='0.0')
        C.lectura(s, pal, self.rec, 8.6, 3.12, C.ANCHO - C.MARGEN - 8.6, 3.7, self.lec['horas'])

    # ------------------------------------------------------------ comparativo
    def comparativo(self):
        pal, A, P = self.pal, self.d['actual'], self.d['anterior']
        ant, act = self.d['mes_ant_nombre'], self.mes
        s = self._contenido('tendencia', 'Comparativo de uso', '%s frente a %s' % (act, ant.lower()), 'comparativo')
        filas = [('Usuarios activos', P['activos'], A['activos'], num),
                 ('Usuarios nuevos', P['nuevos'], A['nuevos'], num),
                 ('Cursos finalizados', P['completados'], A['completados'], num),
                 ('Cursos con finalizaciones', P['cursos_con_finalizacion'], A['cursos_con_finalizacion'], num),
                 ('Horas de formación', P['horas'], A['horas'], lambda x: '%s h' % num(x, 1)),
                 ('Horas por usuario activo', P['prom_horas_usuario'], A['prom_horas_usuario'],
                  lambda x: '%.2f h' % x)]
        x0, w = C.MARGEN, C.ANCHO - 2 * C.MARGEN
        cols = [(x0 + 0.35, 4.6, 'Métrica', PP_ALIGN.LEFT), (x0 + 5.2, 2.0, ant, PP_ALIGN.RIGHT),
                (x0 + 7.4, 2.0, act, PP_ALIGN.RIGHT), (x0 + 9.75, 2.2, 'Variación', PP_ALIGN.CENTER)]
        C.tarjeta(s, pal, x0, 1.62, w, 4.5)
        for cx, cw, t, al in cols:
            C.texto(s, cx, 1.8, cw, 0.3, t, 11, True, pal.suave, al)
        y = 2.25
        for i, (etq, b, c, f) in enumerate(filas):
            if i % 2 == 0:
                C.caja(s, x0 + 0.15, y, w - 0.3, 0.6, pal.tarjeta2, forma=MSO_SHAPE.RECTANGLE)
            C.texto(s, cols[0][0], y, cols[0][1], 0.6, etq, 13, False, pal.texto, anchor=MSO_ANCHOR.MIDDLE)
            C.texto(s, cols[1][0], y, cols[1][1], 0.6, f(b) if b is not None else '—', 13, False,
                    pal.suave, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
            C.texto(s, cols[2][0], y, cols[2][1], 0.6, f(c) if c is not None else '—', 14, True,
                    pal.titulo, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
            var = variacion(c, b)
            if var is None:
                C.texto(s, cols[3][0], y, cols[3][1], 0.6, 'sin dato previo', 10.5, False, pal.suave,
                        PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
            else:
                C.chip(s, pal, cols[3][0] + 0.1, y + 0.13, 2.0, 0.34, var, ant.lower())
            y += 0.62
        C.caja(s, x0, 6.3, w, 0.52, pal.lectura_bg, pal.lectura_borde)
        C.texto(s, x0 + 0.3, 6.3, w - 0.6, 0.52, self.lec['comparativo'], 11.5, False, pal.texto,
                anchor=MSO_ANCHOR.MIDDLE)

    # ------------------------------------------------------------ notas
    def notas(self):
        pal = self.pal
        notas = self.d['notas'][:8]
        ant, act = self.d['mes_ant_nombre'], self.mes
        s = self._contenido('portapapeles', 'Evaluaciones', 'Nota promedio por curso', 'notas')
        C.panel(s, pal, self.rec, C.MARGEN, 1.62, 8.1, 5.2, 'Cursos con examen', 'check')
        x0 = C.MARGEN + 0.35
        cols = [(x0, 4.1, 'Curso', PP_ALIGN.LEFT), (x0 + 4.2, 1.1, ant, PP_ALIGN.RIGHT),
                (x0 + 5.4, 1.1, act, PP_ALIGN.RIGHT), (x0 + 6.6, 0.8, 'Dif.', PP_ALIGN.RIGHT)]
        for cx, cw, t, al in cols:
            C.texto(s, cx, 2.3, cw, 0.28, t, 10.5, True, pal.suave, al)
        y = 2.65
        for i, n in enumerate(notas):
            if i % 2 == 0:
                C.caja(s, x0 - 0.12, y, 7.64, 0.46, pal.tarjeta2, forma=MSO_SHAPE.RECTANGLE)
            C.texto(s, cols[0][0], y, cols[0][1], 0.46, C.corta(n['curso'], 44), 11.5, False, pal.texto,
                    anchor=MSO_ANCHOR.MIDDLE)
            C.texto(s, cols[1][0], y, cols[1][1], 0.46, '%.1f' % n['anterior'] if n['anterior'] is not None
                    else '—', 12, False, pal.suave, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
            C.texto(s, cols[2][0], y, cols[2][1], 0.46, '%.1f' % n['actual'] if n['actual'] is not None
                    else '—', 13, True, pal.titulo, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
            if n['actual'] is not None and n['anterior'] is not None:
                dif = n['actual'] - n['anterior']
                col = pal.bueno if dif > 0.05 else (pal.malo if dif < -0.05 else pal.suave)
                t = ('▲ ' if dif > 0.05 else '▼ ' if dif < -0.05 else '= ') + '%.1f' % abs(dif)
            elif n['actual'] is None:
                col, t = pal.suave, 'sin nota'
            else:
                col, t = pal.suave, 'sin previo'
            C.texto(s, cols[3][0], y, cols[3][1], 0.46, t, 11.5, True, col, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
            y += 0.48
        C.lectura(s, pal, self.rec, 9.0, 1.62, C.ANCHO - C.MARGEN - 9.0, 5.2, self.lec['notas'])

    # ------------------------------------------------------------ hallazgos
    def hallazgos(self):
        pal = self.pal
        filas = self.h.get('filas') or []
        s = self._contenido('foco', 'Hallazgos y recomendaciones', 'Lo que el mes nos dice', 'hallazgos')
        con_h = any((f.get('hallazgo') or '').strip() for f in filas)
        con_r = any((f.get('recomendacion') or '').strip() for f in filas)
        x0, w_total = C.MARGEN, C.ANCHO - 2 * C.MARGEN
        n = len(filas)
        maximo = (5.2 - 0.3 * (n - 1)) / n
        ncols = int(con_h) + int(con_r)
        ancho_col = ((w_total - 1.6 - (2.3 if any(f.get('cifras') for f in filas) else 0) - 0.35)
                     - 0.35 * (ncols - 1)) / max(ncols, 1)
        necesario = 0
        for f in filas:
            t = max(C.alto_texto(f.get(k) or '', ancho_col, 12.5, 1.12) for k in ('hallazgo', 'recomendacion'))
            cif = 0.28 + 0.78 * min(len(f.get('cifras') or []), 3)
            necesario = max(necesario, t + (1.3 if f.get('titulo') else 0.8), cif, 1.6)
        alto = min(maximo, necesario)
        y_ini = 1.62 + (5.2 - (alto * n + 0.3 * (n - 1))) / 2
        for i, f in enumerate(filas):
            y = y_ini + i * (alto + 0.3)
            C.tarjeta(s, pal, x0, y, w_total, alto)
            C.texto(s, x0 + 0.35, y + 0.3, 0.8, 0.6, '%02d' % (i + 1), 30, True, pal.acento_txt)
            prio = f.get('prioridad') or ''
            if prio:
                C.caja(s, x0 + 0.35, y + 1.0, 0.95, 0.3, pal.lectura_bg, radio=0.5)
                C.texto(s, x0 + 0.35, y + 1.0, 0.95, 0.3, prio.upper(), 9, True, pal.acento_txt,
                        PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
            cifras = f.get('cifras') or []
            ancho_cifras = 2.3 if cifras else 0
            tx = x0 + 1.6
            disponible = w_total - (tx - x0) - ancho_cifras - 0.35
            columnas = [(k, t) for k, t in (('HALLAZGO', f.get('hallazgo')), ('RECOMENDACIÓN', f.get('recomendacion')))
                        if (k == 'HALLAZGO' and con_h) or (k == 'RECOMENDACIÓN' and con_r)]
            wc = (disponible - 0.35 * (len(columnas) - 1)) / len(columnas)
            if f.get('titulo'):
                C.texto(s, tx, y + 0.28, disponible, 0.4, f['titulo'], 16, True, pal.titulo)
                ty = y + 0.8
            else:
                ty = y + 0.3
            for j, (k, t) in enumerate(columnas):
                cx = tx + j * (wc + 0.35)
                C.texto(s, cx, ty, wc, 0.25, k, 9.5, True, pal.suave)
                C.texto(s, cx, ty + 0.3, wc, alto - (ty - y) - 0.45, (t or '').strip() or '—', 12.5, False,
                        pal.texto, interlineado=1.12)
            for j, (v, e) in enumerate(cifras[:3]):
                cy = y + 0.28 + j * 0.78
                if cy + 0.7 > y + alto:
                    break
                cx = x0 + w_total - ancho_cifras - 0.2
                C.caja(s, cx, cy, ancho_cifras, 0.68, pal.tarjeta2, pal.borde)
                C.texto(s, cx + 0.18, cy + 0.06, ancho_cifras - 0.3, 0.36, v, 17, True, pal.acento_txt)
                C.texto(s, cx + 0.18, cy + 0.4, ancho_cifras - 0.3, 0.24, e, 9.5, False, pal.suave)

    # ------------------------------------------------------------ cierre
    def cierre(self):
        pal, d = self.pal, self.d
        s = C.nueva(self.prs, pal.primario)
        s.shapes.add_picture(self._ilustracion('cierre'), Inches(C.ANCHO - 5.9), 0, Inches(5.9), Inches(7.5))
        sig = d['mes'] % 12 + 1
        anio_sig = d['anio'] + (1 if d['mes'] == 12 else 0)
        C.texto(s, 0.8, 2.55, 6.4, 1.0, 'Gracias', 54, True, pal.sobre_p)
        C.texto(s, 0.8, 3.6, 6.4, 0.4, '%s  ·  Reporte mensual TalentLMS' % (
            self.cfg.get('marca', {}).get('titulo') or self.cfg['nombre']), 16, False, pal.sobre_p2)
        C.texto(s, 0.8, 4.2, 6.4, 0.4, 'Próximo corte: %s %d' % (mes_titulo(sig).lower(), anio_sig), 14, True,
                pal.acento_sobre_p)

    # ------------------------------------------------------------ armado
    def construir(self, salida):
        self._pies = []
        self._tmp = tempfile.mkdtemp(prefix='reporte_')
        try:
            return self._construir(salida)
        finally:
            shutil.rmtree(self._tmp, ignore_errors=True)

    def _construir(self, salida):
        plan = [self.portada, self.resumen, self.actividad, self.progreso, self.tops, self.horas,
                self.comparativo]
        if any(n['actual'] is not None for n in self.d['notas']):
            plan.append(self.notas)
        if self.h.get('filas'):
            plan.append(self.hallazgos)
        plan.append(self.cierre)
        for f in plan:
            f()
        total = len(self.prs.slides)
        for s in self._pies:
            n = list(self.prs.slides).index(s) + 1
            C.pie(s, self.pal, self.pie_txt, n, total)
        self.prs.save(salida)
        return salida, total


def _ultimo_dia(anio, mes):
    import calendar
    return calendar.monthrange(anio, mes)[1]


def construir(cfg, datos, hallazgos, carpeta_recursos, salida):
    return Deck(cfg, datos, hallazgos, carpeta_recursos).construir(salida)
