# Galería

Todas las imágenes salen de archivos PPTX que la skill generó con datos **ficticios** (`skills/reportes-plataforma/datos/ejemplos/`) y perfiles de marcas **inventadas** (`nucleo/tokens/demo_*.json`). Se regeneran con `python docs/galeria/generar_galeria.py`. Ninguna es una maqueta hecha a mano.

## Dashboards

Comercial, perfil Aurora Logística (pesos colombianos, es-CO). Columnas con el mes resaltado y desviación por región con signo:

![Dashboard comercial](galeria/dashboard_comercial.png)

Capacitación, perfil Bosque Educación (euros, es-ES). Línea con un mes sin dato marcado "s/d" (no se inventa), adopción contra meta e histograma con n anotado:

![Dashboard de capacitación](galeria/dashboard_capacitacion.png)

Proyectos y finanzas en inglés, perfil oscuro Norte Analítica. Cascada con la escala anotada, dispersión con tendencia y r, gantt con la línea de hoy:

![Dashboard de proyectos](galeria/dashboard_proyectos_en.png)

## Presentación ejecutiva

| | |
|---|---|
| ![Portada](galeria/deck_ejecutivo_01_portada.png) | ![Cifras](galeria/deck_ejecutivo_02_cifras.png) |
| ![Gráfica con lectura](galeria/deck_ejecutivo_03_grafica.png) | ![Embudo y cifras](galeria/deck_ejecutivo_05_embudo.png) |
| ![Hallazgos](galeria/deck_ejecutivo_06_hallazgos.png) | ![Cascada (financiera, en inglés)](galeria/deck_financiero_cascada_en.png) |

## Gráficas

![Columnas y ranking](galeria/graficas_columnas_barras.png)

La misma gráfica con tres marcas: la paleta se calcula del primario y el acento.

![Tres marcas](galeria/graficas_misma_grafica_tres_marcas.png)

Gráficas nuevas de la 1.1: apiladas, divergentes, bala, cascada, histograma, dispersión y gantt.

![Composición y cambio](galeria/graficas_composicion_y_cambio.png)
![Flujo, distribución y plan](galeria/graficas_flujo_distribucion_plan.png)

Peor caso: monedas en euros y reales, decimales, negativos, huecos, porcentajes extremos y una paleta de bajo contraste (el texto se corrige solo; el color de la barra no, y la revisión automática lo marca).

![Peor caso](galeria/peor_caso_idiomas_monedas_negativos.png)

## Antes y después

La misma serie con el gráfico por defecto de PowerPoint y con Canaletto: título que dice la conclusión, un color para el dato que importa, meta como referencia, valores medidos y sin rejilla pesada.

| Antes | Después |
|---|---|
| ![Antes](galeria/antes.png) | ![Después](galeria/despues.png) |
