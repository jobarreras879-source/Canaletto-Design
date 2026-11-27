# -*- coding: utf-8 -*-
"""Genera las imágenes de docs/galeria/ con los ejemplos reales de la skill (todos con datos ficticios).

    python docs/galeria/generar_galeria.py

Necesita render a PNG: PowerPoint (Windows) o LibreOffice + PyMuPDF (macOS, Linux). Cada imagen sale de
un PPTX generado por la skill en ese momento; no hay maquetas hechas a mano.
"""
import os
import shutil
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '..', '..'))
SKILL = os.environ.get('CANALETTO_SKILL') or os.path.join(REPO, 'skills', 'reportes-plataforma')
for sub in ('nucleo/scripts', 'graficas/scripts', 'datos/scripts', 'revision/scripts', 'motor/scripts', 'dashboards/scripts',
            'presentaciones/scripts'):
    sys.path.insert(0, os.path.join(SKILL, *sub.split('/')))

from rm.render import exportar_png  # noqa: E402


def png(pptx, nombres):
    """Exporta el PPTX y copia las diapositivas pedidas con su nombre final. nombres = {indice: 'archivo.png'}."""
    tmp = tempfile.mkdtemp(prefix='canaletto_galeria_')
    pngs = exportar_png(pptx, tmp, ancho=1600)
    for i, nombre in nombres.items():
        shutil.copy(pngs[i], os.path.join(AQUI, nombre))
        print('  ', nombre)
    shutil.rmtree(tmp, ignore_errors=True)


def antes_despues(salida):
    """La misma serie con el gráfico por defecto de python-pptx y con el kit de Canaletto."""
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches, Pt
    from marca import cargar, graficas_de
    import componer as C
    perfil = cargar('canaletto')
    g = graficas_de(perfil)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(10), Inches(5.625)
    meses = ['may', 'jun', 'jul', 'ago', 'sep', 'oct']
    valores = [212, 298, 265, 318, 402, 618]
    # antes: gráfico nativo por defecto, título genérico
    s = prs.slides.add_slide(prs.slide_layouts[6])
    tb = s.shapes.add_textbox(Inches(0.45), Inches(0.3), Inches(9), Inches(0.5))
    tb.text_frame.text = 'Finalizaciones'
    tb.text_frame.paragraphs[0].runs[0].font.size = Pt(24)
    datos = CategoryChartData()
    datos.categories = meses
    datos.add_series('Finalizaciones', valores)
    s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.45), Inches(1.0), Inches(9.1), Inches(4.2), datos)
    # después: el kit con la marca y un título que dice la conclusión
    s = prs.slides.add_slide(prs.slide_layouts[6])
    C.fondo(s, perfil)
    C.encabezado(g, s, perfil, 'Octubre cerró con 618 finalizaciones, el mes más alto del semestre',
                 'Finalizaciones por mes, mayo a octubre')
    g.columnas(s, 0.45, 1.3, 9.1, 3.75, meses, valores, resaltar=-1, referencias=[(350, 'Meta')])
    C.pie(g, s, perfil, 'Fuente: ejemplo de Canaletto · datos ficticios')
    prs.save(salida)
    return salida


def main():
    import dashboard
    import presentacion
    tmp = tempfile.mkdtemp(prefix='canaletto_fuentes_')
    print('Dashboards')
    for nombre, archivo in (('aurora_comercial', 'dashboard_comercial.png'), ('bosque_capacitacion', 'dashboard_capacitacion.png'),
                            ('norte_proyectos', 'dashboard_proyectos_en.png')):
        out, _, _ = dashboard.construir(os.path.join(SKILL, 'dashboards', 'ejemplos', nombre + '.json'), tmp)
        png(out, {0: archivo})
    print('Presentaciones')
    out, _, _ = presentacion.construir(os.path.join(SKILL, 'presentaciones', 'ejemplos', 'aurora_ejecutiva.json'), tmp)
    png(out, {0: 'deck_ejecutivo_01_portada.png', 1: 'deck_ejecutivo_02_cifras.png', 2: 'deck_ejecutivo_03_grafica.png',
              4: 'deck_ejecutivo_05_embudo.png', 5: 'deck_ejecutivo_06_hallazgos.png'})
    out, _, _ = presentacion.construir(os.path.join(SKILL, 'presentaciones', 'ejemplos', 'norte_financiera.json'), tmp)
    png(out, {2: 'deck_financiero_cascada_en.png', 3: 'deck_financiero_dispersion_en.png'})
    print('Gráficas')
    galeria = os.path.join(SKILL, 'graficas', 'galeria', 'galeria_graficas.pptx')
    if os.path.exists(galeria):
        png(galeria, {0: 'graficas_columnas_barras.png', 10: 'graficas_misma_grafica_tres_marcas.png',
                      12: 'graficas_composicion_y_cambio.png', 13: 'graficas_flujo_distribucion_plan.png'})
    peor = os.path.join(SKILL, 'graficas', 'galeria', 'peor_caso', 'peor_caso_graficas.pptx')
    if os.path.exists(peor):
        png(peor, {4: 'peor_caso_idiomas_monedas_negativos.png'})
    print('Antes y después')
    png(antes_despues(os.path.join(tmp, 'antes_despues.pptx')), {0: 'antes.png', 1: 'despues.png'})
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
