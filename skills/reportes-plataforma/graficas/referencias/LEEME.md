# Referencias visuales de las gráficas

Imágenes que se usaron para diseñar el kit (`graficas/scripts/graficas.py`). Se miran para tomar ideas de diseño y se redibujan en PowerPoint con formas nativas. **No se pegan en los decks de los clientes.**

En este repositorio solo van las miniaturas de los ejemplos de Apache ECharts (Apache-2.0). Las demás referencias del diseño (paquetes de infografías de Freepik y miniaturas de Python Graph Gallery) se quedan en el equipo del autor: sus licencias no permiten redistribuirlas. Para verlas, búscalas en freepik.com y python-graph-gallery.com (por ejemplo, "ridgeline").

## Miniaturas de ECharts (`web/echarts/`)

| Archivo | Patrón | En el kit |
|---|---|---|
| `bar-background` | Barra con pista de fondo | `barras` |
| `area-stack-gradient`, `line-gradient`, `line-smooth` | Área en degradado, curva suave | `linea` (lavado de área, curva monótona) |
| `gauge-progress`, `gauge-ring` | Medidor de arco abierto y anillos con extremo redondeado | `medidor`, `anillo` |
| `pie-borderRadius`, `pie-half-donut` | Dona con separación y esquinas redondeadas | `dona` |
| `polar-roundCap` | Barras polares con extremo redondeado | `barras_radiales` |
| `calendar-heatmap`, `heatmap-cartesian` | Calendario y mapa de calor de un solo tono | `calendario`, `mapa_calor` |
| `funnel` | Embudo | `embudo` (barras centradas en vez de trapecios) |
| `treemap-simple` | Treemap | `treemap` |
| `boxplot-light-velocity`, `candlestick-simple` | Dispersión por categoría | `rango` |
| `pictorialBar-body-fill` | Figura llena según el porcentaje | `pictograma` |
| `bar-y-category-stack`, `bar-waterfall` | Barras apiladas y cascada | Ver el carrusel (`graficas/carrusel/`) |

El carrusel `graficas/carrusel/catalogo_graficas.html` muestra los 152 diseños que salieron de todas las referencias.
