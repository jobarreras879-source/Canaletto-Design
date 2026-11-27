# -*- coding: utf-8 -*-
"""Revision antes de enviar un reporte al cliente: PPTX (y opcionalmente su Excel).

    python revisar_entrega.py "<proyecto>\\Cliente E\\Septiembre\\Reporte_Cliente E_Septiembre_2026.pptx" --mes Septiembre
    python revisar_entrega.py <deck.pptx> --mes Septiembre --excel <Plantilla_..._LLENO.xlsx> --png

Revisa automaticamente:
  - formas que se salen de la diapositiva (10 x 5.625) o pasan el margen derecho;
  - textos sospechosos: TODO, XXX, lorem, None, nan, %s, {}, BORRADOR, "New course";
  - meses mencionados (para detectar textos copiados del mes anterior: revisar a mano los que no sean --mes);
  - cajas de texto que probablemente no alcanzan para su texto (estimacion por tamano de letra);
  - que cada diapositiva tenga texto y que el archivo abra en PowerPoint (con --png exporta las imagenes y
    arma la hoja de contactos en <carpeta del deck>\\_reporte\\entrega\\).
  - Excel (con --excel): lo abre con Excel, recalcula y busca errores (#REF!, #DIV/0!, #N/A...), cuenta las
    filas de S7 (maximo 2) y revisa que S1 tenga registrados, activos y nuevos.
La revision visual de las imagenes sigue siendo obligatoria: este script solo encuentra lo mecanico.
"""
import argparse
import os
import re
import subprocess
import sys

from pptx import Presentation
from pptx.util import Emu

MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre',
         'Noviembre', 'Diciembre']
# Sin re.I a proposito: "todo" en minusculas es una palabra normal en espanol
SOSPECHOSO = re.compile(r'\bTODO\b|\bXXX\b|[Ll]orem|\bNone\b|\bnan\b|%s|%d|\{\}|BORRADOR|New course|New learning path')
EMU_IN = 914400


def revisar_pptx(ruta, mes):
    prs = Presentation(ruta)
    W, H = prs.slide_width / EMU_IN, prs.slide_height / EMU_IN
    hallazgos, meses = [], {}
    for n, s in enumerate(prs.slides, start=1):
        textos = []
        for sh in s.shapes:
            if sh.left is None or sh.width is None:
                continue
            x, y, w, h = (Emu(v).inches for v in (sh.left, sh.top, sh.width, sh.height))
            completa = x <= 0.02 and w >= W - 0.05      # piezas a sangre (fondos, franjas)
            if not completa and (x + w > W + 0.02 or y + h > H + 0.02 or x < -0.02 or y < -0.02):
                if not (sh.shape_type == 13 and (x + w > W or y < 0)):   # fotos a sangre se permiten
                    hallazgos.append('D%02d: "%s" se sale de la diapositiva (x %.2f-%.2f, y %.2f-%.2f); si es '
                                     'decorativa a sangre esta bien, si es contenido se corta'
                                     % (n, sh.name, x, x + w, y, y + h))
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if not t:
                continue
            textos.append(t)
            if SOSPECHOSO.search(t):
                hallazgos.append('D%02d: texto sospechoso: "%s"' % (n, t[:90]))
            for m in MESES:
                if re.search(r'\b%s\b' % m, t, re.I):
                    meses.setdefault(m, set()).add(n)
            # estimacion de desborde
            tam = max((r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size), default=11)
            if w > 0.3 and h > 0.1 and sh.text_frame.word_wrap is not False:
                por_linea = max(1, int(w / (tam * 0.50 / 72)))
                lineas = sum(max(1, -(-len(p.text) // por_linea)) for p in sh.text_frame.paragraphs if p.text)
                capacidad = h / (tam * 1.22 / 72)
                if lineas > capacidad + 1.0 and lineas >= 2:
                    hallazgos.append('D%02d: posible texto que no cabe (%d lineas en %.1f): "%s"'
                                     % (n, lineas, capacidad, t[:70]))
        if not textos:
            hallazgos.append('D%02d: diapositiva sin texto' % n)
    otros = {m: sorted(v) for m, v in meses.items() if m.lower() != (mes or '').lower()}
    return len(prs.slides), hallazgos, otros


def quien_guardo(ruta):
    """Si el archivo lo guardo PowerPoint (y no python-pptx), devuelve quien: hubo edicion manual."""
    import zipfile
    try:
        z = zipfile.ZipFile(ruta)
        core = z.read('docProps/core.xml').decode('utf-8', 'replace')
        app = z.read('docProps/app.xml').decode('utf-8', 'replace') if 'docProps/app.xml' in z.namelist() else ''
    except Exception:
        return None
    por = re.findall(r'<cp:lastModifiedBy>(.*?)</cp:lastModifiedBy>', core)
    aplic = re.findall(r'<Application>(.*?)</Application>', app)
    # python-pptx deja los metadatos de su plantilla: "Steve Canny" / "Microsoft Macintosh PowerPoint"
    if por and por[0] != 'Steve Canny' and aplic and 'Macintosh' not in aplic[0]:
        return por[0]
    return None


def revisar_excel(ruta):
    """Excel recalcula y guarda una copia temporal (openpyxl no calcula formulas); luego se lee la copia."""
    import tempfile
    import openpyxl
    copia = os.path.join(tempfile.gettempdir(), 'revision_' + os.path.basename(ruta))
    ps = r"""
$ErrorActionPreference = "Stop"
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false
$wb = $xl.Workbooks.Open("{ruta}", 0, $true)
$xl.CalculateFull()
$wb.SaveCopyAs("{copia}")
$wb.Close($false); $xl.Quit()
""".format(ruta=os.path.abspath(ruta), copia=copia)
    if sys.platform == 'win32':
        r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
                           capture_output=True, text=True, timeout=600)
        detalle = r.stderr or r.stdout
    else:
        # macOS o Linux: LibreOffice recalcula al convertir (las funciones raras pueden diferir de Excel)
        import shutil
        soffice = shutil.which('soffice') or shutil.which('libreoffice')
        if not soffice:
            return ['No pude recalcular el Excel: hace falta Excel (Windows) o LibreOffice.'], {}
        tmp = tempfile.mkdtemp(prefix='canaletto_xl_')
        r = subprocess.run([soffice, '--headless', '--convert-to', 'xlsx', '--outdir', tmp, os.path.abspath(ruta)],
                           capture_output=True, text=True, timeout=600)
        hecho = os.path.join(tmp, os.path.basename(ruta))
        if os.path.exists(hecho):
            shutil.move(hecho, copia)
        detalle = r.stderr or r.stdout
    if not os.path.exists(copia):
        return ['No pude abrir el Excel: ' + (detalle or '')[:300]], {}
    wb = openpyxl.load_workbook(copia, data_only=True)
    errores, info = [], {'S1': []}
    for ws in wb.worksheets:
        for fila in ws.iter_rows():
            for c in fila:
                if isinstance(c.value, str) and re.match(r'^#(REF!|DIV/0!|VALUE!|N/A|NAME\?|NUM!|NULL!)', c.value):
                    errores.append('Excel %s!%s = %s' % (ws.title, c.coordinate, c.value))
        if ws.title.startswith('S7'):
            # filas numeradas (columna A = 1..8) con hallazgo o recomendacion escritos
            n = sum(1 for r in range(3, 21)
                    if isinstance(ws.cell(row=r, column=1).value, (int, float)) or
                    str(ws.cell(row=r, column=1).value or '').strip().isdigit()
                    if any(ws.cell(row=r, column=k).value not in (None, '') for k in (2, 3)))
            info['S7_filas'] = n
            if n > 2:
                errores.append('S7 tiene %d filas con contenido (maximo 2)' % n)
        if ws.title.startswith(('S1 ', 'S1-')):
            for r in range(4, 8):
                info['S1'].append((str(ws.cell(row=r, column=1).value or '')[:40], ws.cell(row=r, column=3).value))
    wb.close()
    os.remove(copia)
    return errores, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pptx')
    ap.add_argument('--mes', default='')
    ap.add_argument('--excel')
    ap.add_argument('--png', action='store_true')
    a = ap.parse_args()
    n, hall, otros = revisar_pptx(a.pptx, a.mes)
    print('== %s  (%d diapositivas)' % (os.path.basename(a.pptx), n))
    editor = quien_guardo(a.pptx)
    if editor:
        print('  ! Guardado por ultima vez en PowerPoint por %s: el usuario lo edito a mano. No lo regeneres '
              '(perderia sus cambios); corrige en el archivo o pregunta.' % editor)
    for h in hall:
        print('  !', h)
    if otros:
        print('  Otros meses mencionados (revisar que sea comparativo y no un texto viejo):', otros)
    if a.excel:
        err, info = revisar_excel(a.excel)
        print('  Excel:', os.path.basename(a.excel), '| S7 filas:', info.get('S7_filas'), '| S1:', info.get('S1'))
        for e in err:
            print('  !', e)
    if a.png:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'motor', 'scripts'))
        from rm.render import exportar_png, hoja_contactos
        carpeta = os.path.join(os.path.dirname(os.path.abspath(a.pptx)), '_reporte', 'entrega')
        pngs = exportar_png(a.pptx, carpeta)
        print('  Hoja de contactos:', hoja_contactos(pngs, os.path.join(carpeta, 'hoja_de_contactos.png')))
    if not hall:
        print('  Sin hallazgos mecanicos.')


if __name__ == '__main__':
    main()
