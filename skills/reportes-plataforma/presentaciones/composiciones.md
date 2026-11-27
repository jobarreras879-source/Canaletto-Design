# Presentaciones: composiciones y tipos de deck

Módulo **Slides**: decks genéricos con datos de un dataset normalizado y la marca de un perfil. Para el reporte mensual de un cliente de TalentLMS con tema propio se sigue usando el motor (`motor/flujo_mensual.md`); este módulo es la vía para cualquier otro origen o tipo de presentación.

```bash
python presentaciones/scripts/presentacion.py presentaciones/ejemplos/aurora_ejecutiva.json --png
```

Lee antes `nucleo/sistema_diseno.md`. La especificación sigue `schemas/presentacion.schema.json`.

## Catálogo de composiciones

| Composición | Para qué | Contenido | Cuándo no |
|---|---|---|---|
| `portada` | Abrir el deck | Título, subtítulo, periodo; banda de la marca y logo si hay | — |
| `seccion` | Separar bloques en decks de más de 10 diapositivas | Título sobre el primario | En decks cortos: rompe el ritmo |
| `cifras` | El resumen en números | Hasta 4 KPI grandes con variación y una frase destacada | Si los KPI no tienen periodo de comparación |
| `grafica` | Un hallazgo con su evidencia | Una gráfica grande y, si hace falta, un panel de lectura de 2–3 líneas | Si la gráfica se explica sola, sin lectura |
| `dos_graficas` | Comparar dos vistas del mismo tema | Dos gráficas lado a lado | Si las dos miden lo mismo con escalas distintas: una sola |
| `grafica_cifras` | Una gráfica con las cifras que la acompañan | Gráfica en dos tercios y 1–3 KPI en columna | Con más de 3 KPI |
| `hallazgos` | Hallazgos o recomendaciones | Hasta 3 columnas: cifra opcional, título y texto | Más de 3: prioriza |
| `cierre` | Próximos pasos | Lista numerada con responsable y fecha | — |

El generador avisa si tres diapositivas seguidas usan la misma composición. Todas comparten encabezado (título que dice la conclusión) y pie (deck, fuente y número).

## Secuencias por tipo de presentación

Son puntos de partida; el contenido manda.

| Tipo | Secuencia sugerida |
|---|---|
| Ejecutiva | portada → cifras → grafica (el hallazgo principal) → dos_graficas → hallazgos → cierre |
| Reporte mensual | portada → cifras → grafica (tendencia) → grafica_cifras (detalle) → dos_graficas (comparativo) → hallazgos (máximo 2) |
| Comercial | portada → cifras (ventas contra meta) → grafica (tendencia) → grafica_cifras (embudo) → dos_graficas (regiones) → cierre |
| Educativa | portada → grafica (el concepto con un dato) → dos_graficas → hallazgos (lo que hay que recordar) → cierre |
| Capacitación | portada → cifras (adopción, completados, horas) → grafica (finalizaciones) → grafica (adopción por área contra meta) → hallazgos → cierre |
| Financiera | portada → cifras (ingresos, margen, caja) → grafica (cascada del margen) → dos_graficas (desviaciones y tendencia) → cierre |
| Resultados | portada → cifras → grafica_cifras → hallazgos → cierre |
| Proyecto | portada → grafica (gantt con hoy) → grafica_cifras (avance contra plan) → hallazgos (riesgos) → cierre |
| Comparativa de desempeño | portada → grafica (pendiente o pesas) → dos_graficas (ranking y desviación) → hallazgos |

## Validaciones

Al generar se revisa la especificación (composición repetida, título que falta, lectura de más de 40 palabras) y, después, el PPTX con `revision/scripts/lint_pptx.py`: texto fuera de los límites, encimados, alineación, letra pequeña, colores fuera de la marca, márgenes y densidad. Con `--png` se exporta cada diapositiva para la revisión visual, que sigue siendo obligatoria (`revision/rubrica.md`).

## Limitaciones

- Las composiciones son fijas: no hay editor de retícula. Para algo distinto se escribe un generador propio con el kit (`graficas/scripts/graficas.py`) y las piezas de `marca/scripts/pptx_kit.py`.
- Las notas del orador y las transiciones no se generan.
- La portada no busca imágenes: el logo sale del perfil.
