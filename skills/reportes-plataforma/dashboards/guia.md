# Dashboards

Módulo **Dashboards**: paneles de indicadores en PPTX, estáticos, con la marca de un perfil de tokens y datos de un dataset normalizado. Lee antes `nucleo/sistema_diseno.md` (§2, §6 y §7).

```bash
python dashboards/scripts/dashboard.py dashboards/ejemplos/aurora_comercial.json --png
```

La especificación (`schemas/dashboard.schema.json`) dice el perfil, el dataset, la audiencia, los KPI y los paneles. Hay tres ejemplos con datos ficticios: comercial (`aurora_comercial`), capacitación (`bosque_capacitacion`) y proyectos y finanzas en inglés (`norte_proyectos`). El script valida el esquema y los datos, arma una diapositiva por cada 3 paneles, corre la revisión automática (`revision/scripts/lint_pptx.py`) y, con `--png`, exporta las imágenes para revisarlas a la vista.

## Estático o interactivo

| | Estático (PPTX, este módulo) | Interactivo |
|---|---|---|
| Para qué | Comités, reportes mensuales, documentos que se envían | Explorar, filtrar, ver el detalle |
| Qué hace | Muestra un corte del periodo con su comparación | Filtros, tooltips, cambio de periodo |
| Cómo se hace | `dashboard.py` | Página HTML con la skill `dataviz` (fuera de este módulo) |

Un PPTX no simula interactividad: nada de "botones" de filtro dibujados ni pestañas falsas. Si la especificación pide `"tipo": "interactivo"`, el script se detiene y lo explica.

## Cómo elegir los KPI

1. **Audiencia.** Ejecutivo: resultado y tendencia (4 KPI como máximo). Operativo: lo que la persona puede mover esta semana (hasta 5). Analítico: relaciones y distribuciones (hasta 4 KPI y paneles de dispersión o histograma).
2. **Un KPI entra si cambia una decisión.** Si nadie haría algo distinto al verlo subir o bajar, va a un anexo.
3. **Siempre con contexto:** valor anterior (variación), meta o referencia. Sin anterior, la tarjeta no muestra variación: no se inventa.
4. **Dirección:** `subir_es_bueno: false` en costos, reclamos, tiempos de espera; así la flecha roja y la verde dicen lo correcto.
5. **Porcentajes en puntos:** la variación de una tasa se escribe en puntos ("−1.7 pp"), no en porcentaje del porcentaje.

### KPI de partida por dominio

Son puntos de partida: el dashboard lleva los que el negocio usa, con sus nombres.

| Dominio | Ejecutivo | Operativo |
|---|---|---|
| Recursos humanos | Plantilla, rotación, ausentismo, costo por persona | Vacantes abiertas, días para contratar, bajas del mes |
| Capacitación | Adopción, horas por persona, cursos completados, inversión | Inscritos sin iniciar, cursos vencidos, finalización por área |
| Ventas | Ventas contra meta, crecimiento, margen, clientes nuevos | Embudo por etapa, ticket promedio, ventas por vendedor o región |
| Finanzas | Ingresos, margen, flujo de caja, desviación contra presupuesto | Cuentas por cobrar vencidas, gasto por partida |
| Marketing | Leads calificados, costo por lead, conversión, retorno | Tráfico por canal, campañas activas, tasa de clic |
| Operaciones | Entregas a tiempo, productividad, costo por unidad | Pedidos pendientes, incidencias, utilización |
| Proyectos | Proyectos a tiempo y en presupuesto, avance del portafolio | Hitos de la semana, riesgos abiertos, horas contra plan |
| Tecnología | Disponibilidad, incidentes críticos, tiempo de resolución | Tickets abiertos, cambios desplegados, deuda técnica |
| Analítica web | Sesiones, conversión, ingresos por visita | Páginas con más salida, velocidad, fuentes de tráfico |

## Paneles

- Hasta 3 por diapositiva. `"ancho": 2` da dos tercios a la gráfica principal.
- `"grafica": "auto"` (o sin `grafica`) usa el selector (`graficas/scripts/selector.py`) con el objetivo y la forma de la serie. Se puede fijar una función del kit.
- Un panel puede ser un KPI en anillo o medidor (`{"kpi": "adopcion", "grafica": "medidor"}`).
- Tendencia en la tarjeta: `"tendencias": {"ventas": "ventas_mes"}` dibuja los últimos 6 valores de esa serie.
- Destaca el cambio que importa con la gráfica, no con adornos: resaltar el último mes, la meta como línea, la región que se desvía en el acento.

## Limitaciones

- Solo PPTX 16:9. Un dashboard en Excel con gráficos nativos (openpyxl) no está implementado.
- Los mapas no son nativos: datos por región van en barras ordenadas.
- El texto del título lo escribe quien arma la especificación: debe decir la conclusión, con datos que el panel muestra.
