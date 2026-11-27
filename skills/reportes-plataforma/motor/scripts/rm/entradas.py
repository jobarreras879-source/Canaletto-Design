# -*- coding: utf-8 -*-
"""Encuentra y lee los exportes de TalentLMS de una carpeta de mes.

Los archivos se reconocen por su CONTENIDO (hojas y encabezados), no por el nombre,
porque cada cliente los guarda distinto ("Reprote General...", "Liena de tiempo...",
"escuelagbm_Training_progress_report-1.xlsx", etc.).

Tipos que reconoce:
  informe_general  xlsx con hojas "Visión general" + "Progreso de formación"
  informe_parte    xlsx solo con "Progreso de formación" (2a parte de un export grande)
  timeline         csv con columnas "Tipo de evento" y "Fecha"
  personalizado    csv/xlsx con columnas de curso + estado (reporte personalizado o
                   el viejo "Report_Informe_..." de cursos, con 3 filas de titulo)
  plantilla        xlsx con hojas "S1 - ..." (sin LLENO en el nombre)
  llenado          xlsx con hojas "S1 - ..." y LLENO en el nombre (salida de otro mes)
"""
import csv
import glob
import os

import openpyxl

from .util import clave, norm, parse_fecha, vacio, a_horas, mes_titulo, MESES

HOJA_VISION = 'Visión general'
HOJA_PROGRESO = 'Progreso de formación'


# ---------------------------------------------------------------------------
# Lectura basica
# ---------------------------------------------------------------------------
def _abrir_csv(path):
    for enc in ('utf-8-sig', 'cp1252', 'latin-1'):
        try:
            with open(path, encoding=enc, newline='') as f:
                return list(csv.reader(f))
        except UnicodeDecodeError:
            continue
    raise ValueError('No pude leer %s' % path)


def _es_encabezado_curso(fila):
    ks = {clave(x) for x in fila if x is not None}
    tiene_curso = bool(ks & {'course', 'curso', 'nombre del curso'})
    tiene_estado = bool(ks & {'status', 'estado'})
    return tiene_curso and tiene_estado


def clasificar(path):
    """Devuelve (tipo, info) o (None, None)."""
    nombre = os.path.basename(path)
    if nombre.startswith('~$'):
        return None, None
    ext = os.path.splitext(nombre)[1].lower()
    if ext == '.csv':
        try:
            filas = _abrir_csv(path)
        except Exception:
            return None, None
        if not filas:
            return None, None
        cab = [clave(x) for x in filas[0]]
        if 'tipo de evento' in cab and 'fecha' in cab:
            return 'timeline', {}
        for i, f in enumerate(filas[:6]):
            if _es_encabezado_curso(f):
                return 'personalizado', {'fila_encabezado': i}
        return None, None
    if ext in ('.xlsx', '.xlsm'):
        try:
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        except Exception:
            return None, None
        try:
            hojas = wb.sheetnames
            if HOJA_VISION in hojas and HOJA_PROGRESO in hojas:
                return 'informe_general', {}
            if HOJA_PROGRESO in hojas:
                # TalentLMS parte los exportes grandes: la 2a parte solo trae esta hoja
                return 'informe_parte', {}
            if any(h.startswith('S1 - ') for h in hojas):
                return ('llenado' if 'LLENO' in nombre.upper() else 'plantilla'), {}
            ws = wb.worksheets[0]
            for i, f in enumerate(ws.iter_rows(values_only=True, max_row=8)):
                if _es_encabezado_curso(f):
                    return 'personalizado', {'fila_encabezado': i}
        finally:
            wb.close()
    return None, None


def carpeta_mes(carpeta_cliente, mes):
    """Busca la subcarpeta del mes sin importar mayusculas ('Agosto', 'agosto')."""
    if not os.path.isdir(carpeta_cliente):
        return None
    objetivo = MESES[mes - 1]
    for d in os.listdir(carpeta_cliente):
        p = os.path.join(carpeta_cliente, d)
        if os.path.isdir(p) and clave(d) == objetivo:
            return p
    return None


def inventario(carpeta):
    """{tipo: [(path, info), ...]} de todos los archivos reconocibles de la carpeta."""
    inv = {}
    for p in sorted(glob.glob(os.path.join(carpeta, '*'))):
        if os.path.isdir(p):
            continue
        tipo, info = clasificar(p)
        if tipo:
            inv.setdefault(tipo, []).append((p, info))
    return inv


# ---------------------------------------------------------------------------
# Informe general ("Progreso de formación")
# ---------------------------------------------------------------------------
def leer_informe_general(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        # Vision general: secciones con pares etiqueta/valor
        vg, seccion = {}, 'general'
        for r in (wb[HOJA_VISION].iter_rows(values_only=True) if HOJA_VISION in wb.sheetnames else []):
            if not r or r[0] is None:
                continue
            etiqueta = str(r[0]).strip()
            valor = r[1] if len(r) > 1 else None
            if valor is None:
                seccion = etiqueta
                continue
            vg.setdefault(seccion, {})[etiqueta] = valor
        info = vg.get('Comunicar información', {})

        filas = list(wb[HOJA_PROGRESO].iter_rows(values_only=True))
        cab = [clave(x) for x in filas[0]]

        def col(*nombres):
            for n in nombres:
                if n in cab:
                    return cab.index(n)
            return None
        c_nom, c_ape, c_user = col('nombre'), col('apellido(s)', 'apellido'), col('user', 'usuario')
        c_mail, c_curso = col('correo electronico', 'email'), col('nombre del curso', 'curso')
        c_est, c_fin, c_hora = col('estado'), col('fecha de finalizacion'), col('hora', 'tiempo')
        c_mat = col('matriculado')
        c_cod = col('codigo del curso')

        ins = []
        for r in filas[1:]:
            if not r or all(v is None for v in r):
                continue
            if c_nom is not None:
                user = ('%s %s' % (r[c_nom] or '', r[c_ape] or '' if c_ape is not None else '')).strip()
            else:
                user = str(r[c_user] or '').strip()
            ins.append(dict(
                user=' '.join(user.split()),
                mail=norm(r[c_mail]) if c_mail is not None else norm(user),
                curso=' '.join(str(r[c_curso] or '').replace('\xa0', ' ').split()),
                cod=('' if c_cod is None or vacio(r[c_cod]) else str(r[c_cod]).strip()),
                estado=r[c_est],
                ffin=parse_fecha(r[c_fin]) if c_fin is not None else None,
                matric=parse_fecha(r[c_mat]) if c_mat is not None else None,
                horas=a_horas(r[c_hora]) if c_hora is not None else 0.0,
            ))

        usuarios = 0
        if 'Usuarios' in wb.sheetnames:
            usuarios = sum(1 for r in list(wb['Usuarios'].iter_rows(values_only=True))[1:]
                           if r and r[0] is not None)
        return dict(
            path=path,
            dominio=str(info.get('Dominio') or '').strip(),
            tipo_informe=str(info.get('Tipo de informe') or '').strip(),
            fecha_envio=parse_fecha(info.get('Fecha de envío')),
            vision=vg,
            inscripciones=ins,
            padron_historico=usuarios,
        )
    finally:
        wb.close()


# ---------------------------------------------------------------------------
# Reporte personalizado / reporte de cursos
# ---------------------------------------------------------------------------
ALIAS = {
    'nombre': ('nombre', 'name', 'first name'),
    'apellido': ('apellido(s)', 'apellido', 'last name', 'surname'),
    'user': ('user', 'usuario', 'username'),
    'mail': ('email', 'correo electronico', 'e-mail', 'correo'),
    'curso': ('course', 'curso', 'nombre del curso'),
    'estado': ('status', 'estado'),
    'hora': ('time', 'hora', 'tiempo'),
    'nota': ('average score', 'puntuacion media', 'nota media', 'score'),
    'ffin': ('completion date', 'fecha de finalizacion'),
    'matric': ('enrolled on', 'matriculado'),
}


def leer_personalizado(path, fila_encabezado=0):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.csv':
        filas = _abrir_csv(path)
    else:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        filas = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
        wb.close()
    cab = [clave(x) for x in filas[fila_encabezado]]
    idx = {}
    for campo, nombres in ALIAS.items():
        for n in nombres:
            if n in cab:
                idx[campo] = cab.index(n)
                break

    def v(r, campo):
        i = idx.get(campo)
        return r[i] if i is not None and i < len(r) else None

    out, notas_numericas = [], []
    for r in filas[fila_encabezado + 1:]:
        if not r or all(vacio(x) for x in r):
            continue
        if 'nombre' in idx:
            user = ('%s %s' % (v(r, 'nombre') or '', v(r, 'apellido') or '')).strip()
        else:
            user = str(v(r, 'user') or '').strip()
        nota = v(r, 'nota')
        if isinstance(nota, (int, float)):
            notas_numericas.append(float(nota))
        out.append(dict(
            user=' '.join(user.split()),
            mail=norm(v(r, 'mail')),
            curso=' '.join(str(v(r, 'curso') or '').replace('\xa0', ' ').split()),
            estado=v(r, 'estado'),
            ffin=parse_fecha(v(r, 'ffin')),
            matric=parse_fecha(v(r, 'matric')),
            horas=a_horas(v(r, 'hora')),
            nota_raw=nota,
        ))
    # En los xlsx de TalentLMS la nota viene como fraccion (0.85) y en los csv como '85%'.
    escala = 100.0 if notas_numericas and max(notas_numericas) <= 1.0 else 1.0
    for d in out:
        d['nota'] = _nota(d.pop('nota_raw'), escala)
    return dict(path=path, filas=out, tiene_ffin='ffin' in idx, tiene_nota='nota' in idx,
                columnas=[c for c in idx])


def _nota(v, escala):
    if isinstance(v, (int, float)):
        return float(v) * escala
    s = str(v or '').strip().replace('%', '').replace(',', '.')
    if vacio(s):
        return None
    try:
        return float(s)
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Linea de tiempo
# ---------------------------------------------------------------------------
EV_LOGIN = {'iniciar sesion', 'login'}
EV_REGISTRO = {'registro', 'registration'}
EV_FINALIZACION = {'finalizacion', 'completion'}
EV_CERTIFICADO = {'certificado', 'certificate'}
EV_APROBADO = {'aprobado', 'passed'}
EV_NO_APROBADO = {'no aprobado', 'not passed'}


def leer_timeline(path):
    filas = _abrir_csv(path)
    cab = [clave(x) for x in filas[0]]

    def i(*n):
        for x in n:
            if x in cab:
                return cab.index(x)
        return None
    c_tipo, c_user, c_mail = i('tipo de evento'), i('user', 'usuario'), i('correo electronico', 'email')
    c_obj, c_ev, c_fecha = i('objeto'), i('event', 'evento'), i('fecha')
    out = []
    for r in filas[1:]:
        if len(r) <= max(c_tipo, c_fecha):
            continue
        d = parse_fecha(r[c_fecha])
        if d is None:
            continue
        out.append(dict(
            tipo=clave(r[c_tipo]),
            user=' '.join(str(r[c_user] or '').split()) if c_user is not None else '',
            mail=norm(r[c_mail]) if c_mail is not None else '',
            objeto=r[c_obj] if c_obj is not None else '',
            evento=r[c_ev] if c_ev is not None else '',
            fecha=d,
        ))
    return out


# ---------------------------------------------------------------------------
# Salida de un mes anterior (para respaldo del comparativo)
# ---------------------------------------------------------------------------
def leer_llenado(path):
    """Valores clave de un Excel ya llenado de otro mes (S1 y S5 columna 'Mes Actual')."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        s1, s5 = wb['S1 - Actividad Usuarios'], wb['S5 - Comparativo Uso']
        val = lambda ws, c: ws[c].value if isinstance(ws[c].value, (int, float)) else None
        return dict(path=path, registrados=val(s1, 'C4'), activos=val(s1, 'C5'),
                    nuevos=val(s1, 'C6'), horas=val(s5, 'C6'), completados=val(s5, 'C8'))
    finally:
        wb.close()
