# Criterio visual para revisar diapositivas de reporte

Guía de criterio visual aportada por el usuario (28/10/2026), pensada para dashboards empresariales. Los reportes son diapositivas de 10 × 5.625 in, así que la primera parte la traduce al formato. **Lee solo la parte 1 y el checklist.** La guía original completa (parte 2) es para consultar un punto concreto.

## Parte 1 — Cómo se aplica a nuestras diapositivas

### Lo que aplica directamente
| Criterio | Qué mirar en la diapositiva |
|---|---|
| **Escaneo Z/F y 3 niveles** | Arriba a la izquierda, lo más importante (KPI o mensaje). Nivel 1: tarjetas con la cifra y, si hay mes anterior, su cambio. Nivel 2: gráfica o comparativo. Nivel 3: tabla de detalle. Una diapositiva que invierte ese orden (tabla grande y KPI abajo) es candidata a cambio. |
| **Data-ink (Tufte)** | La mayor parte de lo dibujado debe ser dato. Sombras, bordes gruesos, biseles, degradados sin función y adornos que no informan son candidatos a quitar. Excepción: el **elemento distintivo de marca** del cliente (retícula y estrellas de Cliente C, bloque amarillo y pato de Cliente I, franja y píldora de Cliente E, etc.) se conserva; lo que no se agrega es más decoración encima. |
| **80/20 neutro vs. color** | Fondos y estructura neutros; el color saturado se reserva para el dato que importa y para la marca. Si todo está de color, nada destaca. |
| **Color funcional** | Rojo = caída o alerta (poco), ámbar = atención, verde o color de marca = bien. Máximo 5 a 7 colores por gráfica. Los umbrales del semáforo están en `sistema_visual.md`. |
| **No depender solo del color** | La alerta o el cambio llevan también ▲ ▼ o texto. Prueba mental: en escala de grises, ¿se siguen distinguiendo los datos y las alertas? Contraste de texto mínimo 4.5:1 (cuidado con gris claro sobre fondo suave y texto blanco sobre amarillo o naranja medio). |
| **Alineación** | Texto a la izquierda; **números y horas alineados a la derecha** en tablas, para comparar cifras. Si una columna de cifras está a la izquierda o centrada, es un defecto a corregir. |
| **Cifras tabulares** | Los dígitos deben ocupar el mismo ancho para que las columnas se alineen. Fuentes seguras: Calibri, Segoe UI, Consolas (las tres traen cifras tabulares por defecto). Con Century Gothic, revisa la alineación a la vista. |
| **Escala tipográfica** | KPI principal 24 a 32 pt; título de tarjeta o widget 12 a 14 pt; etiquetas, ejes y notas 8 a 10 pt. Menos de 8 pt no se lee proyectado. El símbolo (%, h, USD) un poco menor o más ligero que la cifra. |
| **Gráficas** | Pastel solo con 2 o 3 porciones; con más categorías, barras horizontales ordenadas. Líneas sin suavizado artificial. Cuadrícula en gris muy tenue o sin cuadrícula. Etiquetar directamente en lugar de depender de la leyenda cuando se pueda. |
| **Cifras largas** | Resumir cuando desborda ("1.25M", "167 h" en lugar de "167h 01m 33s"). El espacio de la cifra debe prever el valor más largo posible (ver errores en `sistema_visual.md`). |
| **Grilla y tarjetas** | Espaciado con múltiplos constantes (en pulgadas: 0.05, 0.1, 0.15, 0.25). Mismo margen entre tarjetas, mismo alto en una fila, bordes de 1 pt o fondo suave, sin sombras pesadas ni bordes negros. |
| **Densidad** | Reporte directivo = densidad cómoda: aire alrededor, pocas cifras por diapositiva. Si una diapositiva tiene más de ~8 cifras o 2 bloques de texto, es candidata a dividir o a recortar. |

### Lo que casi no aplica (no lo propongas como cambio)
- Skeleton screens y estados de carga (son de interfaz viva).
- Estados vacíos: salvo cuando una diapositiva no tiene datos del mes; ahí basta una línea corta, no una pantalla de ayuda.
- Sparklines dentro de las tarjetas: solo si ya hay serie por días o meses y cabe sin saturar. No las pidas si el reporte tiene solo mes actual y anterior.
- Tamaños en píxeles: usa los puntos y pulgadas de arriba.

### Cómo pesa frente a las otras reglas
1. **Marca del cliente** (conservar su línea gráfica) manda sobre este criterio.
2. **Texto breve** (`texto.md`) y **valor** (`criterio_de_valor.md`) siguen vigentes: este criterio dice *qué se ve mal*, esos dicen *si vale la pena corregirlo*.
3. Un incumplimiento de esta guía es un **candidato**, no una orden. Solo se cambia si la prueba de valor lo aprueba (error, lectura más rápida, texto de sobra o dato accionable).

### Checklist de 5 segundos (por diapositiva)
1. ¿Se entiende el estado general en 5 segundos, con un único punto focal claro?
2. En blanco y negro, ¿se distinguen los datos y las alertas?
3. ¿Cada gráfico, línea y color cumple una función, o hay adornos?
4. ¿Números a la derecha y textos a la izquierda en las tablas?
5. ¿Hay coherencia y se lee sin esfuerzo (tamaños, márgenes, contraste)?

### Para el cliente externo (de una investigación del usuario, 28/10/2026)
El cliente no explora datos: quiere saber si su inversión funciona, qué cambió y qué sigue.
- **3-30-300:** el KPI arriba a la izquierda se entiende en 3 s; la gráfica o el comparativo explican la causa en 30 s; la tabla (y el Excel) sirven para auditar en 300 s.
- **Un número sin comparación no es un dato:** cada KPI lleva ▲▼ contra el mes anterior cuando ese dato existe (el motor lo recalcula). Sin mes anterior (lanzamiento, cliente nuevo) no se inventa. Una meta solo aparece si el cliente la fijó (ej. las 150 licencias de Cliente C).
- **Impacto antes que actividad:** primero finalizaciones, adopción, notas y horas de formación; los inicios de sesión son contexto.
- **Máximo 5 a 7 componentes por diapositiva.** Si hay más, se divide o se recorta.
- **Redondeo:** horas y promedios sin segundos ni decimales de sobra ("167 h"). Los conteos de personas y finalizaciones se quedan exactos, porque los hallazgos piden la cifra exacta.
- **Prueba del cliente:** ¿entiende su situación en menos de 1 minuto? ¿las métricas principales reflejan formación completada, personas y metas? ¿cada número tiene comparación? ¿hay un qué pasó y un qué sigue (S7)?
- **No aplica a un PPT y Excel estáticos:** drill-down, filtros, dominio propio, tiempo real, móvil, analítica embebida, métricas de marketing (ROAS, CAC).
- **No se agrega resumen ejecutivo.** El usuario no lo quiere en sus reportes. El mensaje lo llevan los hallazgos de S7 (máximo 2 ítems) y los títulos de las diapositivas; no se propone un bloque de "comentarios del estratega".

### Referencias visuales: qué mirar (de una investigación del usuario, 28/10/2026)
Regla de fondo: huir del estilo "concepto de Dribbble o Pinterest" (degradados fosforescentes, sombras exageradas, 3D). Se ve llamativo y no sirve para leer datos de negocio. Los referentes reales son Stripe, Mercury/Ramp, Shopify Admin y Linear/Vercel; en sistemas de datos, IBM Carbon (Data Visualization) y Shopify Polaris (Analytics). Bob no navega la web: usa solo estos 4 detalles, traducidos a diapositiva.
1. **Tarjeta de KPI:** título pequeño en gris (10 a 12 pt), cifra grande en negrita (24 a 30 pt) y la comparativa al lado en una pastilla pequeña ("▲ 12% vs agosto").
2. **Bordes:** borde fino de 0.75 a 1 pt en gris muy suave (como #E5E7EB) en lugar de sombra difusa. En fondo oscuro, blanco a ~10% de opacidad.
3. **Tablas:** fila holgada (unos 0.3 in con texto de 10 pt), divisorias casi invisibles y números a la derecha. Una tabla apretada o con rejilla marcada es candidata a cambio.
4. **Gráfica simple:** 3 o 4 líneas horizontales tenues, o ninguna, en lugar de la rejilla completa.
- **Estilo oscuro tipo Linear/Vercel:** solo si la marca del cliente ya es oscura (por ejemplo el carbón de Cliente I). No se cambia el fondo de un cliente por esto.
- **No aplica:** barra lateral, selectores de fecha, filtros y flujos de navegación (galerías Mobbin, Page Flows, Saasframe), ni las librerías de componentes web (Tremor, shadcn, Tailwind UI): son para interfaces vivas.

### Los 12 criterios de Canva para validar un diseño, aplicados a diapositivas (artículo pegado por el usuario, 28/10/2026)
Preguntas que se hacen los diseñadores en planeación, diseño y revisión. Los marcados con ★ no estaban cubiertos antes; el resto refuerza lo que ya dice esta guía.

| # | Criterio | Qué mirar en la diapositiva |
|---|---|---|
| 1 ★ | **Punto focal** | Una sola cosa con el mayor peso visual: la cifra clave o el mensaje del título. Se logra con tamaño, grosor, color o posición, no con adornos. Sin punto focal, o con varios que compiten, es candidato a cambio. |
| 2 | **Flujo visual** | El ojo va del punto focal al resto sin perderse. Ayudan la repetición (mismas tarjetas, mismas viñetas), secciones claras y espacio en blanco. Lo rompen: sin jerarquía, sin punto focal o diapositiva atiborrada. |
| 3 | **Equilibrio y alineación** | Bordes alineados entre sí y con los márgenes, tarjetas de una fila del mismo alto, peso repartido. Un lado cargado y el otro vacío, o un elemento "chueco", se nota. |
| 4 | **Tipografías que combinan** | Pocas familias (la de la marca y la del cuerpo) y de tono acorde. No se exige serifa con sans: las fuentes salen de la marca y de Office. |
| 5 | **Legibilidad** | Tamaño suficiente para proyectarse, contraste texto/fondo (4.5:1) y fuentes decorativas solo en un título o palabra destacada, nunca en párrafos ni en tablas. |
| 6 ★ | **Forma y fondo** | El diseño sirve al mensaje. Una foto, ilustración o adorno que no refuerza el tema ni la marca distrae: se quita. |
| 7 | **Contraste** | De tamaño, grosor y color para destacar lo importante, sin llegar a lo estridente. |
| 8 ★ | **Uso del espacio** | **Proximidad:** lo relacionado junto y lo no relacionado separado. **Espacio en blanco** justo: poco abarrota; mucho rompe la relación entre los elementos. |
| 9 ★ | **Tono** | Colores y tipografía acordes al propósito y a la marca. Un reporte corporativo es sobrio; el tono lúdico de Cliente I viene de su marca, no de un gusto del momento. |
| 10 | **Armonía de color** | Pocos colores sin choques: marca + neutros + semáforo para datos (máximo 5 a 7). |
| 11 | **Va de acuerdo con el brief** | El "brief" es la línea de marca del cliente, los colores de su tema de TalentLMS y lo que pidió el usuario. Salirse por gusto personal es lo que hay que evitar. |
| 12 | **Imágenes en alta calidad** | Nítidas al tamaño usado, sin pixelar ni estirar y sin texto incrustado de la web (ver `lucas` y `casos.md`). |

No aplica de ese artículo (es de afiches, logos y empaques): simetría radial, prueba de impresión y espacio de color para imprenta.

---

## Parte 2 — Guía original (consultar solo un punto concreto)

GUÍA DE CRITERIO VISUAL PARA EL DISEÑO DE DASHBOARDS EMPRESARIALES

Un dashboard corporativo no es una pieza artística decorativa; es una herramienta analítica de alta precisión. Su diseño debe optimizar la toma de decisiones críticas en segundos y reducir la fatiga visual de directivos y analistas.

### 1. Jerarquía visual y arquitectura de información
- **Patrones de escaneo (Z y F):** ubicación de las métricas clave del negocio (KPIs globales como ingresos, margen o usuarios) en la esquina superior izquierda. La información de tendencia y detalle debe fluir de forma descendente.
- **Data-ink ratio (Edward Tufte):** la mayor parte de los píxeles debe mostrar datos reales. Se descartan sombras excesivas, líneas de división gruesas, biseles o gradientes decorativos que distraigan.
- **División en 3 niveles de información:**
  - Nivel 1: resumen rápido (tarjetas de KPI con valor actual y % de cambio).
  - Nivel 2: contexto y comportamiento (gráficos de tendencia o comparación temporal).
  - Nivel 3: detalle granular (tablas y listados estructurados).

### 2. Criterio cromático y semántica de color
- **Regla 80/20 (fondo neutro vs. color):** el 80% de la interfaz debe ser neutra (grises calibrados, blancos o fondos oscuros controlados). El color saturado se reserva exclusivamente para los datos y puntos de acción crítica.
- **Colores funcionales estructurados:**
  - Alertas: rojo (error, caída crítica), ámbar/amarillo (advertencia, métrica en riesgo), verde (crecimiento, éxito).
  - Categóricos: tonos contrastantes para grupos independientes (máximo de 5 a 7 tonos distintos por gráfico).
  - Secuenciales / divergentes: escalas de luminosidad de un mismo color o dos extremos neutros para mapas de calor y volúmenes.
- **Accesibilidad cromática (daltonismo y WCAG):** nunca depender únicamente del color para comunicar. Se debe acompañar de flechas (▲ ▼), símbolos o textos de apoyo que mantengan un ratio de contraste mínimo de 4.5:1 (WCAG AA).

### 3. Tipografía numérica y micro-diseño tipográfico
- **Cifras tabulares (monoespaciadas):** uso obligatorio de fuentes donde cada número ocupa el mismo ancho horizontal. Esto garantiza que las columnas numéricas en tablas se alineen verticalmente sin desfasarse.
- **Escala tipográfica contenida:**
  - Cifras de KPI principal: 24 px a 32 px (Medium o Bold).
  - Títulos de tarjetas/widgets: 14 px a 16 px (Semibold).
  - Etiquetas de ejes y micro-datos: 11 px a 12 px (Regular con contraste atenuado).
- **Jerarquía de signos y unidades:** los símbolos como $, % o USD deben tener menor peso visual o un tamaño ligeramente menor que el valor numérico principal.
- **Alineación de datos:** textos alineados a la izquierda; números y monedas alineados estrictamente a la derecha para facilitar la lectura comparativa de cifras.

### 4. Selección correcta de gráficos (data viz accuracy)
- **Control del gráfico circular (pie chart):** se limita a un máximo de 2 o 3 porciones bien diferenciadas. Para más de 3 categorías, siempre se usan gráficos de barras horizontales.
- **Gráficos de líneas e integridad:** líneas limpias sin suavizados artificiales excesivos que puedan sugerir datos falsos en periodos intermedios.
- **Ejes y cuadrículas sutiles:** líneas guía en gris tenue (10% a 15% de opacidad) para no competir con el trazo de los datos.
- **Micro-visualizaciones (sparklines y bullet charts):** minigráficos integrados dentro de las tarjetas de KPI para mostrar la tendencia de los últimos días sin sobrecargar el espacio.

### 5. Sistema de grillas, modularidad y densidad
- **Sistema de 8 pt / 4 pt:** todo el espaciado (márgenes, paddings y distancias entre tarjetas) debe basarse en múltiplos de 4 u 8 píxeles para mantener ritmo y consistencia.
- **Diseño basado en tarjetas (card-based UI):** contenedores limpios con bordes suaves de 1 px o fondos en leve contraste, evitando el uso de sombras pesadas o bordes negros.
- **Gestión de la densidad:**
  - Densidad compacta: para roles operativos y analíticos que requieren ver gran volumen de datos en una sola pantalla.
  - Densidad cómoda: con mayor espacio negativo (whitespace) para dashboards directivos o ejecutivos.

### 6. Estados de interfaz y diseño preventivo
- **Carga de datos (skeleton screens):** estructuras grises animadas que respetan el tamaño exacto de los gráficos y tarjetas antes de que carguen los datos, evitando saltos de pantalla (layout shifts).
- **Estados vacíos (empty states):** mensajes e iconos discretos que expliquen por qué no hay datos y cuál es el paso siguiente (ej.: cambiar filtros, sincronizar cuentas).
- **Gestión de valores extremos:** previsión del diseño ante números extraordinariamente altos o bajos (ej.: truncamiento inteligente como $1.25M en lugar de $1,250,000 para que no se desborde el contenedor).
