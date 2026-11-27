# -*- coding: utf-8 -*-
"""Arma graficas/catalogo.json: los 152 diseños del carrusel con metadatos, votos y estado en PowerPoint.

    python graficas/scripts/construir_catalogo.py            # escribe graficas/catalogo.json
    python graficas/scripts/construir_catalogo.py --resumen  # además imprime cuántos hay por estado

Fuente única de verdad:
  - lista de diseños: las llamadas add(...) de graficas/carrusel/catalogo_graficas.html;
  - votos del usuario: graficas/carrusel/votos.json;
  - metadatos por tipo y estado de implementación: las tablas TIPOS y clasificar() de este archivo.
Si portas un diseño a graficas.py, actualiza clasificar() y vuelve a correr el script (las pruebas
comprueban que cada función marcada como implementada exista en la clase Graficas).
"""
import argparse
import json
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
GRAFICAS = os.path.dirname(AQUI)
CARRUSEL = os.path.join(GRAFICAS, 'carrusel', 'catalogo_graficas.html')
VOTOS = os.path.join(GRAFICAS, 'carrusel', 'votos.json')
SALIDA = os.path.join(GRAFICAS, 'catalogo.json')

CATEGORIAS = {
    'comparacion': 'Comparar magnitudes entre categorías',
    'tendencia': 'Cambio en el tiempo',
    'distribucion': 'Cómo se reparten los valores',
    'correlacion': 'Relación entre dos o más medidas',
    'composicion': 'Partes de un total',
    'jerarquia': 'Peso de cada elemento dentro de un conjunto anidado',
    'kpi': 'Una cifra clave con su contexto',
    'progreso': 'Avance contra una meta o un plan',
    'flujo': 'Etapas, conversiones y movimientos',
    'geografico': 'Datos por lugar',
    'financiero': 'Importes, variaciones y conciliaciones',
    'estadistico': 'Dispersión, mediana y forma de los datos',
}

# Metadatos por función del carrusel: categoría principal y secundarias, datos que pide, cuántas
# categorías caben, gráfico nativo de Office equivalente (cuando el cliente necesita editar los datos
# en la hoja), casos de uso y reglas de accesibilidad específicas.
_A_TEXTO = 'Texto en tinta, nunca en el color del dato'
_A_LEYENDA = 'Con 2 series o más, leyenda y rótulos directos: la identidad nunca depende solo del color'
TIPOS = {
    'columnas': dict(cat='comparacion', sec=['tendencia'], datos='etiquetas[str], valores[num>=0]', n='2–12 periodos o categorías',
                     office='column_clustered', usos=['Finalizaciones por mes', 'Ventas por trimestre', 'Altas por sede'],
                     acc=[_A_TEXTO, 'El resaltado va en color y el resto en gris; el valor resaltado lleva rótulo']),
    'columnasGrupo': dict(cat='comparacion', sec=['composicion'], datos='etiquetas[str], series[(nombre, valores[num>=0])]',
                          n='2–6 categorías × 2–3 series', office='column_clustered', usos=['Dos o tres meses por área', 'Real contra plan por región'],
                          acc=[_A_LEYENDA]),
    'columnasNeg': dict(cat='comparacion', sec=['financiero'], datos='etiquetas[str], valores[num]', n='3–10 filas',
                        office='column_clustered', usos=['Variación por curso o producto'], acc=['El signo va escrito en cada valor']),
    'barras': dict(cat='comparacion', sec=[], datos='etiquetas[str], valores[num>=0]', n='3–10 filas (el resto en "Otros")',
                   office='bar_clustered', usos=['Ranking de cursos, productos o vendedores'], acc=[_A_TEXTO, 'Nombres largos recortados con "…", nunca encimados']),
    'barrasApiladas': dict(cat='composicion', sec=['comparacion'], datos='etiquetas[str], series[(nombre, valores[num>=0])]',
                           n='3–8 filas × 2–5 partes', office='bar_stacked', usos=['Estado de inscripciones por curso', 'Canales por región'],
                           acc=[_A_LEYENDA, 'Separación de 2 px entre partes']),
    'divergentes': dict(cat='comparacion', sec=['financiero'], datos='etiquetas[str], valores[num]', n='3–12 filas',
                        office='bar_clustered', usos=['Cambio frente al mes anterior', 'Desviación contra presupuesto'],
                        acc=['El signo va escrito en cada valor; la dirección no depende solo del color']),
    'espejo': dict(cat='comparacion', sec=[], datos='etiquetas[str], izquierda[num>=0], derecha[num>=0]', n='3–8 filas',
                   office=None, usos=['Inscritos frente a completaron por área', 'Pirámide de edades'], acc=[_A_LEYENDA]),
    'bala': dict(cat='progreso', sec=['kpi'], datos='etiquetas[str], valores[num>=0], meta[num]', n='1–8 filas',
                 office=None, usos=['Adopción contra meta', 'Ventas contra cuota'], acc=['La meta es una marca con forma propia, no solo un color']),
    'progresoVertical': dict(cat='progreso', sec=['comparacion'], datos='etiquetas[str], valores[0–1]', n='3–8 categorías',
                             office='column_clustered', usos=['Porcentaje de avance por área'], acc=[_A_TEXTO]),
    'pesas': dict(cat='comparacion', sec=['tendencia'], datos='etiquetas[str], antes[num], despues[num]', n='3–10 filas',
                  office=None, usos=['Mes anterior contra mes actual por área'], acc=[_A_LEYENDA]),
    'lineas': dict(cat='tendencia', sec=[], datos='etiquetas[str], series[(nombre, valores[num|None])]', n='5–24 periodos, hasta 4 series',
                   office='line', usos=['Usuarios activos por mes', 'Ingresos mensuales'], acc=[_A_LEYENDA, 'Línea de 2 pt y punto final con anillo']),
    'areaApilada': dict(cat='composicion', sec=['tendencia'], datos='etiquetas[str], series[(nombre, valores[num>=0])]',
                        n='6–24 periodos × 2–4 series', office='area_stacked', usos=['Cómo crece el total y quién aporta'], acc=[_A_LEYENDA]),
    'multiples': dict(cat='tendencia', sec=['comparacion'], datos='etiquetas[str], series[(nombre, valores)]', n='3–9 paneles',
                      office=None, usos=['Una mini tendencia por área'], acc=['Misma escala en todos los paneles']),
    'pendiente': dict(cat='comparacion', sec=['tendencia'], datos='etiquetas[str], antes[num], despues[num]', n='2–8 filas',
                      office='line_markers', usos=['Cambio entre dos momentos por área'], acc=['Valor y nombre escritos en ambos extremos']),
    'bump': dict(cat='tendencia', sec=['comparacion'], datos='periodos[str], series[(nombre, posiciones[int])]', n='3–7 elementos',
                 office=None, usos=['Cómo se mueve un ranking mes a mes'], acc=[_A_LEYENDA]),
    'lineaTiempo': dict(cat='progreso', sec=['flujo'], datos='hitos[(fecha, título, cifra|None)]', n='3–7 hitos', office=None,
                        usos=['Oleadas de un lanzamiento', 'Fases de un proyecto'], acc=['Lo actual se distingue por forma (anillo), no solo color']),
    'lineaTiempoV': dict(cat='progreso', sec=['flujo'], datos='hitos[(fecha, título, cifra|None)]', n='3–8 hitos', office=None,
                         usos=['Hitos de un proyecto en vertical'], acc=[_A_TEXTO]),
    'anillosTiempo': dict(cat='progreso', sec=['kpi'], datos='periodos[str], valores[0–1]', n='3–6 periodos', office=None,
                          usos=['Un porcentaje por año'], acc=[_A_TEXTO]),
    'calendario': dict(cat='distribucion', sec=['tendencia'], datos='año, mes, por_dia{dia: num>=0}', n='1 mes', office=None,
                       usos=['Actividad diaria del mes'], acc=['Escala de un solo tono con leyenda "Menos – Más"']),
    'calAnual': dict(cat='distribucion', sec=['tendencia'], datos='valores diarios de un año', n='365 días', office=None,
                     usos=['Actividad histórica'], acc=['Escala de un solo tono con leyenda']),
    'anillo': dict(cat='kpi', sec=['progreso'], datos='valor[0–1]', n='1 valor', office='doughnut',
                   usos=['Adopción', 'Tasa de finalización'], acc=['El porcentaje va escrito en el centro']),
    'medidor': dict(cat='kpi', sec=['progreso'], datos='valor[0–1]', n='1 valor', office='doughnut',
                    usos=['Porcentaje contra el total posible'], acc=['Extremos 0% y 100% rotulados']),
    'dona': dict(cat='composicion', sec=[], datos='partes[(nombre, num>=0)]', n='2–5 partes', office='doughnut',
                 usos=['Estado de las inscripciones', 'Mezcla de canales'], acc=[_A_LEYENDA, 'Separación entre partes']),
    'miniDonas': dict(cat='kpi', sec=['composicion'], datos='indicadores[(nombre, valor[0–1])]', n='2–4 indicadores', office='doughnut',
                      usos=['Tres tasas lado a lado'], acc=[_A_TEXTO]),
    'anillosConc': dict(cat='composicion', sec=['kpi'], datos='partes[(nombre, valor[0–1])]', n='2–4 partes', office=None,
                        usos=['Porcentaje por estado'], acc=[_A_LEYENDA]),
    'radiales': dict(cat='comparacion', sec=['progreso'], datos='partes[(nombre, valor[0–1])]', n='2–5 categorías', office=None,
                     usos=['Adopción por área o país'], acc=['Nombre y valor escritos al inicio de cada arco']),
    'segmentada': dict(cat='composicion', sec=['kpi'], datos='partes[(nombre, num>=0)]', n='2–6 partes', office='bar_stacked_100',
                       usos=['Un total partido en estados'], acc=[_A_LEYENDA]),
    'waffle': dict(cat='composicion', sec=['kpi'], datos='valor[0–1]', n='1 valor (o hasta 4 grupos)', office=None,
                   usos=['"68 de cada 100"'], acc=['El valor va escrito además de dibujado']),
    'pictograma': dict(cat='kpi', sec=['composicion'], datos='valor[0–1], total', n='10 o 100 figuras', office=None,
                       usos=['"7 de cada 10"'], acc=['El valor va escrito además de dibujado']),
    'cuenco': dict(cat='kpi', sec=['comparacion'], datos='partes[(nombre, valor[0–1])]', n='2–4 categorías', office=None,
                   usos=['Porcentaje por área en medio círculo'], acc=[_A_TEXTO]),
    'treemap': dict(cat='jerarquia', sec=['composicion'], datos='partes[(nombre, num>0)]', n='3–8 partes (el resto en "Otros")', office=None,
                    usos=['Concentración: cuánto pesa cada curso o producto'], acc=['Nombre y porcentaje dentro de cada rectángulo si caben']),
    'listaMedidores': dict(cat='progreso', sec=['comparacion'], datos='filas[(nombre, valor[0–1])]', n='3–8 filas', office='bar_clustered',
                           usos=['Avance por área en una lista'], acc=[_A_TEXTO]),
    'anilloDoble': dict(cat='kpi', sec=['comparacion'], datos='dos valores [0–1]', n='2 valores', office='doughnut',
                        usos=['Dos medidas concéntricas'], acc=[_A_LEYENDA]),
    'mosaico': dict(cat='composicion', sec=['comparacion'], datos='matriz categoría × estado', n='3–6 × 2–4', office=None,
                    usos=['Áreas por estado con ancho proporcional'], acc=[_A_LEYENDA]),
    'likert': dict(cat='distribucion', sec=['comparacion'], datos='preguntas[(texto, [5 conteos])]', n='2–8 preguntas', office='bar_stacked_100',
                   usos=['Encuestas de satisfacción'], acc=['Escala divergente con neutral gris; leyenda con las 5 respuestas']),
    'histograma': dict(cat='distribucion', sec=['estadistico'], datos='valores[num|None]', n='20 valores o más, 5–12 rangos', office='column_clustered',
                       usos=['Personas por horas de formación', 'Tickets por tiempo de respuesta'], acc=['Se anota n y cuántos quedaron sin dato']),
    'puntos': dict(cat='distribucion', sec=['estadistico'], datos='valores por grupo', n='—', office=None, usos=[], acc=[]),
    'rango': dict(cat='estadistico', sec=['distribucion'], datos='etiquetas[str], estadisticos[(min, q1, mediana, q3, max)]', n='3–8 filas',
                  office=None, usos=['Notas por curso', 'Tiempos por proceso'], acc=['La mediana se marca con forma propia']),
    'crestas': dict(cat='distribucion', sec=['estadistico'], datos='grupos[(nombre, valores[num])]', n='3–8 grupos', office=None,
                    usos=['Horas para terminar por curso'], acc=['Mediana marcada en cada cresta']),
    'densidad': dict(cat='estadistico', sec=['distribucion'], datos='valores[num]', n='50 valores o más', office=None,
                     usos=['Forma de una distribución'], acc=['Mediana escrita']),
    'violin': dict(cat='estadistico', sec=['distribucion'], datos='grupos[(nombre, valores[num])]', n='2–6 grupos', office=None,
                   usos=['Distribución por grupo'], acc=['Mediana escrita']),
    'dispersion': dict(cat='correlacion', sec=['estadistico'], datos='puntos[(nombre, x, y[, z])]', n='5–60 puntos', office='xy_scatter',
                       usos=['Inscritos frente a finalización', 'Precio frente a volumen'], acc=['Nombres en los puntos clave; r escrito si hay tendencia']),
    'mapaCalor': dict(cat='distribucion', sec=['comparacion'], datos='filas[str], columnas[str], matriz[num]', n='hasta 12 × 24', office=None,
                      usos=['Ingresos por hora y día', 'Retención por cohorte'], acc=['Un solo tono; valores en las celdas o escala']),
    'matrizBurbujas': dict(cat='correlacion', sec=['comparacion'], datos='filas × columnas con tamaño', n='hasta 8 × 8', office=None,
                           usos=['Curso por área'], acc=['Valor escrito en las burbujas grandes']),
    'embudo': dict(cat='flujo', sec=['progreso'], datos='etapas[(nombre, num>=0)] decrecientes', n='3–6 etapas', office='bar_clustered',
                   usos=['Inscritos → iniciaron → completaron', 'Visitas → leads → ventas'], acc=['Conversión escrita entre etapas']),
    'cascada': dict(cat='financiero', sec=['flujo'], datos="pasos[(nombre, valor, 'total'|'delta')]", n='3–9 pasos', office='waterfall (solo Office 2016+, no python-pptx)',
                    usos=['Conciliación de usuarios', 'Puente de utilidad o presupuesto'], acc=['Signo escrito en cada paso; si la escala no empieza en cero, se anota']),
    'sankey': dict(cat='flujo', sec=[], datos='nodos y flujos', n='—', office=None, usos=[], acc=[]),
    'chevrones': dict(cat='flujo', sec=['progreso'], datos='etapas[(nombre, num)]', n='3–6 etapas', office=None, usos=['Ruta de un programa'], acc=[_A_TEXTO]),
    'escalones': dict(cat='progreso', sec=['flujo'], datos='oleadas[(nombre, acumulado)]', n='3–6 escalones', office=None, usos=['Personas acumuladas por oleada'], acc=[_A_TEXTO]),
    'ciclo': dict(cat='flujo', sec=[], datos='pasos[str]', n='3–6 pasos', office=None, usos=['Ciclo de un curso obligatorio'], acc=[_A_TEXTO]),
    'podio': dict(cat='comparacion', sec=['kpi'], datos='tres primeros [(nombre, num)]', n='3', office=None, usos=['Las tres áreas con más avance'], acc=[_A_TEXTO]),
    'tablaBarras': dict(cat='comparacion', sec=[], datos='filas con columnas y una barra', n='3–12 filas', office=None, usos=['Ranking con detalle'], acc=[_A_TEXTO]),
    'gantt': dict(cat='progreso', sec=['flujo'], datos='tareas[(nombre, inicio, fin)], hoy', n='3–12 tareas', office='bar_stacked (truco con serie invisible)',
                  usos=['Plan de un lanzamiento', 'Cronograma de proyecto'], acc=['El estado va en la leyenda; la línea de hoy lleva rótulo']),
    'radar': dict(cat='comparacion', sec=['estadistico'], datos='ejes[str], series[(nombre, valores[0–1])]', n='5–8 ejes, 1–2 series', office='radar',
                  usos=['Competencias por área'], acc=[_A_LEYENDA, 'Difícil de leer con precisión: úsalo para el perfil, no para comparar cifras']),
    'cifras': dict(cat='kpi', sec=[], datos='valor, etiqueta, delta, periodo, tendencia[num]', n='1–4 cifras', office=None,
                   usos=['Cifras clave del mes con variación'], acc=['Variación con flecha y texto, nunca solo color', 'Siempre con periodo de comparación']),
}


def _flags(opts):
    """Opciones del diseño que cambian el tipo o el estilo (estilo, apiladas, pct, meta...)."""
    f = {}
    m = re.search(r"estilo: '(\w+)'", opts)
    if m:
        f['estilo'] = m.group(1)
    for clave in ('apiladas', 'pct', 'boxplot', 'iqr', 'burbujas', 'cuadrantes', 'tendencia', 'horizontal', 'una',
                  'tres', 'vertical', 'cohortes', 'escalon', 'promedio', 'ticks', 'aguja', 'bandas', 'area', 'valores: false'):
        if re.search(r'\b%s\b' % re.escape(clave.split(':')[0]) + (r': false' if ':' in clave else r': true'), opts):
            f[clave.split(':')[0]] = True
    for clave in ('meta', 'banda', 'anot', 'negativo', 'tramo', 'grupos', 'prev', 'res', 'barrido', 'total', 'forma',
                  'marcadores', 'etiquetas'):
        m = re.search(r'\b%s: ([^,}]+)' % clave, opts)
        if m:
            f[clave] = m.group(1).strip()
    return f


def clasificar(fn, f):
    """Estado en PowerPoint: (estado, función del kit, ejemplo, limitación)."""
    est = f.get('estilo')
    if fn == 'columnas':
        if est in (None,) and not f.get('meta') and not f.get('promedio'):
            return 'implementada', 'columnas', "g.columnas(s, x, y, w, h, ['may', 'jun', 'jul'], [212, 298, 402], resaltar=-1)", None
        if f.get('meta') or f.get('promedio'):
            return 'implementada', 'columnas', "g.columnas(s, x, y, w, h, meses, valores, resaltar=-1, referencias=[(350, 'Meta')])", None
        return 'variante', 'columnas', None, 'Estilo decorativo (%s) sin función nueva: se logra ajustando columnas()' % est
    if fn == 'columnasGrupo':
        if f.get('apiladas'):
            return 'implementada', 'apiladas', ("g.apiladas(s, x, y, w, h, areas, [('Completados', [...]), ('En progreso', [...])]%s)"
                                                % (', porcentaje=True' if f.get('pct') else '')), None
        return 'implementada', 'columnas', "g.columnas(s, x, y, w, h, areas, [sep, oct], series=['Septiembre', 'Octubre'])", 'Hasta 3 series'
    if fn == 'columnasNeg':
        return 'equivalente', 'divergentes', "g.divergentes(s, x, y, w, h, cursos, variaciones)", 'En el kit va en barras horizontales, que leen mejor los nombres'
    if fn == 'barras':
        if est is None:
            return 'implementada', 'barras', "g.barras(s, x, y, w, h, cursos, valores, resaltar=0)", 'Más de 10 filas se agrupan en "Otros"'
        if est == 'progreso':
            return 'parcial', 'barras', None, 'Sin el círculo con el porcentaje al inicio'
        if est == 'marcador':
            return 'planificada', None, None, 'Falta la marca fina del mes anterior; mientras, usa pesas()'
        return 'variante', 'barras', None, 'Estilo (%s) que no cambia la lectura; no se porta' % est
    if fn == 'barrasApiladas':
        return 'implementada', 'apiladas', ("g.apiladas(s, x, y, w, h, cursos, series, orientacion='barras'%s, colores='ordinal')"
                                            % (', porcentaje=True' if f.get('pct') else '')), None
    if fn in ('divergentes', 'bala', 'pendiente', 'gantt', 'cascada'):
        ej = {'divergentes': "g.divergentes(s, x, y, w, h, cursos, [38, 24, -6, -12])",
              'bala': "g.bala(s, x, y, w, h, areas, [0.82, 0.71, 0.48], meta=0.75)",
              'pendiente': "g.pendiente(s, x, y, w, h, areas, sep, oct, nombres=('Septiembre', 'Octubre')%s)" % (', resaltar=3' if f.get('res') else ''),
              'gantt': "g.gantt(s, x, y, w, h, [('Piloto', 0, 3), ('Oleada 1', 3, 7)], hoy=5)",
              'cascada': "g.cascada(s, x, y, w, h, [('Inicio', 1180, 'total'), ('Altas', 64, 'delta'), ('Bajas', -21, 'delta'), ('Cierre', 1223, 'total')])"}[fn]
        return 'implementada', fn, ej, None
    if fn == 'pesas':
        if f.get('tres') or f.get('vertical'):
            return 'planificada', None, None, 'Variante de pesas (%s) aún no portada' % ('tres meses' if f.get('tres') else 'vertical')
        return 'implementada', 'pesas', "g.pesas(s, x, y, w, h, areas, sep, oct)", None
    if fn == 'lineas':
        if any(k in f for k in ('escalon', 'banda', 'anot', 'meta', 'tramo')) or (f.get('res') and fn == 'lineas'):
            return 'planificada', None, None, 'Opción de línea (escalón, banda, nota, meta, tramo o serie resaltada) aún no portada'
        if f.get('negativo'):
            return 'implementada', 'linea', "g.linea(s, x, y, w, h, meses, [('Variación', valores)], minimo_cero=False)", None
        if f.get('marcadores') or f.get('etiquetas'):
            return 'parcial', 'linea', "g.linea(s, x, y, w, h, meses, [('Finalizaciones', valores)], suave=False)", \
                'El kit marca solo el último punto; marcadores y valores en cada punto aún no están'
        return 'implementada', 'linea', "g.linea(s, x, y, w, h, meses, [('Activos', valores)])", None
    if fn == 'histograma':
        if f.get('horizontal'):
            return 'planificada', None, None, 'Histograma horizontal aún no portado'
        return 'implementada', 'histograma', "g.histograma(s, x, y, w, h, horas, clases=10, rango=(0, 10), unidad=' h')", None
    if fn == 'dispersion':
        return 'implementada', 'dispersion', ("g.dispersion(s, x, y, w, h, puntos%s)" % (
            ', tamanos=True' if f.get('burbujas') else ', cuadrantes=True' if f.get('cuadrantes') else ', tendencia=True' if f.get('tendencia') else '')), None
    if fn == 'lineaTiempo':
        return 'implementada', 'linea_tiempo', "g.linea_tiempo(s, x, y, w, h, hitos, actual=2)", None
    if fn == 'calendario':
        return ('implementada' if not f.get('valores') else 'parcial'), 'calendario', "g.calendario(s, x, y, w, h, 2026, 10, por_dia)", None
    if fn == 'anillo':
        return ('implementada' if est in (None, 'fino') else 'parcial'), 'anillo', "g.anillo(s, x, y, 1.6, 0.68, etiqueta='adopción')", \
            (None if est in (None, 'fino') else 'Estilo %s sin opción propia' % est)
    if fn == 'medidor':
        if f.get('ticks') or f.get('aguja') or f.get('bandas'):
            return 'planificada', None, None, 'Marcas, aguja o bandas del medidor aún no portadas'
        return 'implementada', 'medidor', "g.medidor(s, x, y, 2.0, 0.74, barrido=%s)" % (f.get('barrido') or 240), None
    if fn == 'dona':
        if est in (None, 'fina'):
            return 'implementada', 'dona', "g.dona(s, x, y, 1.8, estados, rotulo_centro='inscripciones')", None
        return 'planificada', None, None, 'Variante de dona (%s) aún no portada' % est
    if fn == 'radiales':
        return 'implementada', 'barras_radiales', "g.barras_radiales(s, x, y, 2.4, adopcion_por_area)", None
    if fn == 'segmentada':
        return 'implementada', 'segmentada', "g.segmentada(s, x, y, 4.5, estados)", None
    if fn == 'waffle':
        if f.get('forma') or f.get('grupos'):
            return 'planificada', None, None, 'Waffle de círculos o por grupos aún no portado'
        return 'implementada', 'waffle', "g.waffle(s, x, y, 1.4, 0.68)", None
    if fn == 'pictograma':
        return ('implementada' if not f.get('total') else 'parcial'), 'pictograma', "g.pictograma(s, x, y, 2.0, 0.7)", \
            ('Cuadrícula de 100 figuras: funciona, pero las figuras quedan muy pequeñas' if f.get('total') else None)
    if fn == 'treemap':
        return ('implementada' if est is None else 'planificada'), ('treemap' if est is None else None), \
            ("g.treemap(s, x, y, w, h, cursos)" if est is None else None), (None if est is None else 'Treemap en tonos aún no portado')
    if fn == 'rango':
        if f.get('boxplot'):
            return 'equivalente', 'rango', "g.rango(s, x, y, w, h, cursos, estadisticos)", 'El kit dibuja rango con 50% central y mediana, sin bigotes con valores atípicos'
        return 'implementada', 'rango', "g.rango(s, x, y, w, h, cursos, estadisticos)", None
    if fn == 'crestas':
        return 'implementada', 'crestas', "g.crestas(s, x, y, w, h, grupos)", None
    if fn == 'mapaCalor':
        return 'implementada', 'mapa_calor', "g.mapa_calor(s, x, y, w, h, dias, horas, matriz)", \
            ('Cohortes: la matriz triangular aún no se dibuja vacía arriba a la derecha' if f.get('cohortes') else None)
    if fn == 'embudo':
        if est is None:
            return 'implementada', 'embudo', "g.embudo(s, x, y, w, h, etapas)", None
        return 'planificada', None, None, 'Embudo %s aún no portado' % est
    if fn == 'cifras':
        if est == 'tarjetas':
            return 'implementada', 'cifra', "g.cifra(s, x, y, 2.6, 1.2, '322', 'Usuarios activos', delta=0.06, periodo='vs septiembre', tendencia=serie)", None
        return 'planificada', None, None, 'Estilo de cifra (%s) aún no portado; cifra() cubre la tarjeta con tendencia' % est
    return 'planificada', None, None, None


# prioridad de lo que falta portar: lo más útil en reportes de empresa primero
PRIORIDAD_ALTA = {'likert', 'areaApilada', 'multiples', 'espejo', 'tablaBarras', 'lineas', 'listaMedidores', 'cifras', 'embudo'}
PRIORIDAD_BAJA = {'chevrones', 'ciclo', 'podio', 'cuenco', 'anillosTiempo', 'calAnual', 'violin', 'mosaico', 'escalones',
                  'lineaTiempoV', 'anillosConc', 'anilloDoble', 'miniDonas', 'matrizBurbujas', 'densidad', 'bump', 'radar'}


def construir():
    with open(CARRUSEL, encoding='utf-8') as f:
        html = f.read()
    with open(VOTOS, encoding='utf-8') as f:
        votos = json.load(f)
    voto = {v[0]: 'si' for v in votos['si']}
    voto.update({v[0]: 'no' for v in votos['no']})
    patron = re.compile(r"^add\('([^']+)', '([^']+)', '((?:[^'\\]|\\.)*)', (\w+)(?:, (.*?))?\);\s*$")
    out, n = [], 0
    for linea in html.split('\n'):
        if not linea.startswith("add('"):
            continue
        m = patron.match(linea)
        if not m:
            raise SystemExit('No entendí esta línea del carrusel: ' + linea[:120])
        n += 1
        fam, nombre, uso, fn, resto = m.groups()
        resto = resto or ''
        pal = re.search(r"'(azul|verde|oscuro)'\s*$", resto)
        opts = resto[:pal.start()] if pal else resto
        f = _flags(opts)
        gid = 'g%03d' % n
        tipo = TIPOS[fn]
        estado, funcion, ejemplo, limite = clasificar(fn, f)
        if voto.get(gid) == 'no':
            estado, funcion, ejemplo = 'rechazada', None, None
        elif pal:
            estado = 'variante' if estado in ('implementada', 'equivalente') else estado
            limite = 'Misma gráfica con otra paleta: se logra con paleta(...) del perfil de marca'
        prioridad = None
        if estado in ('planificada', 'parcial'):
            prioridad = 'alta' if fn in PRIORIDAD_ALTA else ('baja' if fn in PRIORIDAD_BAJA else 'media')
        out.append({
            'id': gid, 'nombre': nombre, 'familia': fam, 'categoria': tipo['cat'], 'categorias_secundarias': tipo['sec'],
            'descripcion': uso, 'casos_uso': tipo['usos'], 'datos': tipo['datos'], 'categorias_recomendadas': tipo['n'],
            'formatos': {'pptx_formas': estado in ('implementada', 'parcial', 'equivalente', 'variante') and funcion is not None,
                         'html_svg': True, 'grafico_nativo_office': tipo['office']},
            'accesibilidad': tipo['acc'] + ['Validar la paleta con el validador de dataviz antes de entregar'],
            'ejemplo': ejemplo, 'estado': estado, 'funcion_pptx': funcion, 'renderer_carrusel': fn,
            'paleta_demo': pal.group(1) if pal else 'base', 'voto': voto.get(gid), 'prioridad': prioridad,
            'limitaciones': limite,
        })
    return {'version': 1, 'fuente': 'graficas/carrusel/catalogo_graficas.html + votos.json',
            'categorias': CATEGORIAS,
            'estados': {'implementada': 'Existe en graficas.py con el mismo diseño',
                        'equivalente': 'Se cubre con otra función del kit que dice lo mismo',
                        'parcial': 'Existe, pero sin alguna opción del diseño',
                        'variante': 'Mismo diseño con otro estilo o paleta; no necesita código propio',
                        'planificada': 'Aprobado por el usuario y pendiente de portar',
                        'rechazada': 'El usuario votó que no: no se propone'},
            'sin_diseno': {'geografico': 'No hay diseño aprobado. Para datos por país o región usa barras ordenadas; '
                                         'un mapa coroplético solo como imagen (no editable) y con la tabla al lado.'},
            'graficas': out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--resumen', action='store_true')
    a = ap.parse_args()
    cat = construir()
    with open(SALIDA, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(cat, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('catálogo:', SALIDA, '|', len(cat['graficas']), 'diseños')
    if a.resumen:
        from collections import Counter
        print(' por estado:', dict(Counter(g['estado'] for g in cat['graficas'])))
        print(' por categoría:', dict(Counter(g['categoria'] for g in cat['graficas'])))
        print(' funciones del kit usadas:', sorted({g['funcion_pptx'] for g in cat['graficas'] if g['funcion_pptx']}))


if __name__ == '__main__':
    main()
