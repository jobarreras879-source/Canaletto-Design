# Catálogo de gráficas

Qué gráfica va con cada dato, cómo se llama en el kit y cuándo no usarla. El kit es `graficas/scripts/graficas.py` (python-pptx, formas nativas y editables). Lee este archivo antes de poner o cambiar una gráfica.

- **Selector:** `python graficas/scripts/selector.py <objetivo> [--categorias N --series N --negativos ...]` propone la función según el objetivo (comparación, tendencia, distribución, correlación, composición, jerarquía, KPI, progreso, flujo, geográfico, financiero, estadístico) y la forma de los datos. Nunca propone un diseño rechazado ni una función que no exista.
- **Catálogo con metadatos:** `graficas/catalogo.json` (lo arma `graficas/scripts/construir_catalogo.py` desde el carrusel y los votos): id, nombre, categoría, casos de uso, estructura de datos, cantidad recomendada, formatos, accesibilidad, ejemplo, estado y limitaciones de los 152 diseños.

## Contenido
1. Cómo se usa el kit
2. Paleta de marca y validación
3. Qué gráfica para cada dato (reportes de TalentLMS)
4. Reglas de diseño
5. Carrusel de diseños y votos del usuario
6. Pruebas: galería y peor caso

## 1. Cómo se usa el kit

```python
import sys
sys.path.insert(0, '<carpeta de la skill>/graficas/scripts')
from graficas import Graficas, paleta, num, pct, con_signo, formatos

p = paleta('008C99', acento='C27A12')                 # colores de la marca del cliente
g = Graficas(p, fuente='Segoe UI', fuente_cifras='Segoe UI Semibold', idioma='es')   # también 'en' y 'pt'
# con un perfil de tokens: from marca import cargar, graficas_de; g = graficas_de(cargar('demo_aurora'))
g.columnas(diapositiva, 0.45, 1.25, 4.2, 3.7, ['may', 'jun', 'jul'], [212, 298, 402], resaltar=-1)
```

- Medidas en pulgadas sobre la diapositiva de 10 × 5.625 in (márgenes 0.45 a 9.55). Cada gráfica queda agrupada: se mueve como una sola pieza.
- `paleta(fondo='1E2427')` para decks de fondo oscuro: tintas, pistas y rejilla se recalculan solas.
- Solo fuentes de Windows y Office. Las cifras de 20 pt o más llevan el tracking de `apple-design` §15 de forma automática.
- Formatos: `num(1224)` da "1,224"; `pct(0.68)` da "68%"; `con_signo(-8)` da "−8". Por idioma y moneda: `formatos('es-ES', 'EUR')` devuelve `num`, `pct`, `moneda` y `moneda_compacta` ("1,3 M €"); `numero(1224.5, 1, 'pt-BR')` da "1.224,5".
- **Datos que no encajan:** el kit nunca los cambia. Un `None` se marca "s/d" (columnas, línea) o corta la línea; el histograma anota cuántos faltan. Negativos donde no caben (columnas, barras, apiladas) o una cascada que no suma levantan `DatosNoValidos` con la sugerencia de qué gráfica usar.

| Función | Para qué |
|---|---|
| `columnas(s, x, y, w, h, etiquetas, valores, resaltar=, series=, valores_visibles=, eje=)` | Periodos o categorías; una resaltada o hasta 3 series agrupadas |
| `barras(..., etiquetas, valores, resaltar=, pista=True, max_filas=10)` | Ranking con pista de fondo; nombres largos arriba de la barra |
| `piruletas(...)` | Ranking con tallo y punto, para muchas filas |
| `pesas(..., etiquetas, antes, despues, nombres=)` | Antes y después por fila |
| `linea(..., etiquetas, series=[(nombre, valores)], area=, suave=)` | Tendencia; una serie lleva lavado de área |
| `minilinea(s, x, y, w, h, valores)` | Tendencia mínima dentro de una tarjeta |
| `anillo(s, x, y, d, valor, etiqueta=)` | Un porcentaje contra su total |
| `medidor(s, x, y, w, valor, barrido=240)` | Porcentaje en arco abierto (180 = semicírculo) |
| `segmentada(s, x, y, w, partes)` | Un total en partes (la forma preferida) |
| `dona(s, x, y, d, partes, rotulo_centro=)` | Vistazo de 2 a 5 partes no parejas |
| `waffle(s, x, y, lado, valor)` | "68 de cada 100" |
| `pictograma(s, x, y, w, valor, total=10, por_fila=)` | "7 de cada 10" con personas |
| `barras_radiales(s, x, y, d, partes)` | Hasta 5 porcentajes en arcos |
| `embudo(..., etapas)` | Inscritos → iniciaron → completaron → certificados |
| `mapa_calor(..., filas, columnas, matriz)` | Hora × día, curso × mes |
| `calendario(..., anio, mes, por_dia)` | Actividad de cada día del mes |
| `treemap(..., partes)` | Concentración: cuánto pesa cada curso |
| `crestas(..., grupos)` | Forma de la distribución por grupo (ridgeline) |
| `rango(..., etiquetas, estadisticos)` | Mínimo, 50% central, mediana y máximo por fila |
| `cifra(s, x, y, w, h, valor, etiqueta, delta=, periodo=, tendencia=)` | Tarjeta de una cifra con variación y tendencia |
| `linea_tiempo(..., hitos, actual=)` | Oleadas o hitos de un lanzamiento |
| `apiladas(..., etiquetas, series, orientacion='columnas' o 'barras', porcentaje=, colores='serie' o 'ordinal')` | Composición de cada total; al 100% para comparar la mezcla |
| `divergentes(..., etiquetas, valores)` | Cambio o desviación con signo: lo que sube a la derecha, lo que baja a la izquierda |
| `cascada(..., pasos=[(nombre, valor, 'total' o 'delta')], base_cero=)` | Del total inicial al final; verifica que sume y anota si la escala no empieza en cero |
| `bala(..., etiquetas, valores, meta, bandas=)` | Cada fila contra su meta |
| `pendiente(..., etiquetas, antes, despues, resaltar=)` | Cambio entre dos momentos |
| `histograma(..., valores, clases=, rango=)` | Distribución, con n y faltantes anotados |
| `dispersion(..., puntos=[(nombre, x, y[, z])], tamanos=, tendencia=, cuadrantes=)` | Relación entre dos medidas, con r si hay tendencia |
| `gantt(..., tareas=[(nombre, inicio, fin)], hoy=)` | Plan de un proyecto o lanzamiento |
| `columnas(..., referencias=[(350, 'Meta')] o 'promedio')` | Columnas con línea de meta o de promedio |

## 2. Paleta de marca y validación

Los colores salen de la marca del cliente (su tema de TalentLMS o su web; ver `marca/`). `paleta()` calcula el resto: pasos claros del mismo tono para pistas y rellenos, gris de de-énfasis, rejilla y tintas con contraste suficiente.

Antes de entregar, valida los colores de serie con el validador de la skill `dataviz` (`scripts/validate_palette.js` en la carpeta de esa skill):

```bash
node "<carpeta de dataviz>/scripts/validate_palette.js" "008C99,C27A12" --mode light
```

Si un color de la marca falla (se ve gris, poco contraste, se confunde con otro para daltónicos), usa el paso más cercano que pase, con el mismo tono, en lugar de cambiar de color. Los estados bueno y malo (`positivo`, `negativo`) se usan solo para variaciones y siempre van con flecha y texto.

Paletas de la galería que pasan todas las revisiones: teal `008C99` + ámbar `C27A12` (+ azul `4A5BC4` y ciruela `B04F86` para 3 y 4 series), azul `3554B0` + coral `E8664D`, verde `2E7D4F` + mostaza `BA7F0A`, y fondo oscuro `1E2427` con `2BA597` + `C4862A`.

## 3. Qué gráfica para cada dato

| Dato del reporte | Primera opción | Alternativa | Evita |
|---|---|---|---|
| Finalizaciones por mes (6 meses) | `columnas` con el mes actual resaltado | `linea` si son 7 o más | Columnas de colores distintos |
| Usuarios activos en el tiempo | `linea` con área | `columnas` con eje | Doble eje |
| Cursos con más finalizaciones u horas | `barras` con pista | `piruletas` si son muchas filas | Dona de cursos |
| Mes anterior frente al actual, por área | `pesas` | `columnas` agrupadas (hasta 5 áreas) | Dos donas |
| Adopción o tasa de finalización | `anillo` o `medidor` (uno por diapositiva) | `waffle` o `pictograma` si la frase es "X de cada 100" | Pastel de 2 partes |
| Estado de las inscripciones | `segmentada` | `dona` si la línea de marca ya la usa | Más de 6 partes |
| Embudo de avance | `embudo` | `columnas` decrecientes | Trapecios 3D |
| Adopción por área o país (hasta 5) | `barras_radiales` | `barras` si son más o están parejas | |
| Actividad por día del mes | `calendario` | `columnas` diarias | |
| Ingresos por hora y día | `mapa_calor` | | Más de 7 clases de color |
| Un curso concentra muchas finalizaciones | `treemap` | `barras` | |
| Notas por curso (examen que no mide) | `rango` | caja y bigotes (carrusel) | Promedios sin dispersión; puntos por persona (rechazado) |
| Horas para terminar, por curso | `crestas` | `rango` | |
| Cifras clave con variación | `cifra` con tendencia | | Cifras sin periodo de comparación |
| Despliegue por oleadas | `linea_tiempo` | `gantt` | |
| Estado por área o curso (varios totales) | `apiladas` (`colores='ordinal'`) | `apiladas` al 100% | Varias donas |
| Cambio por curso frente al mes anterior | `divergentes` | `pesas` | Columnas de dos colores sin signo |
| Del registrado inicial al final (altas y bajas) | `cascada` | `cifra` con variación | Dos columnas sin el puente |
| Adopción por área contra una meta | `bala` | `barras` | Semáforo sin cifras |
| Horas por persona | `histograma` | `crestas` por grupo | El promedio solo |
| Inscritos frente a finalización por curso | `dispersion` (`cuadrantes=True`) | `barras` de tasa | Doble eje |

## 4. Reglas de diseño

Vienen de `dataviz`, `impeccable`, `apple-design`, `emil-design-eng` y `taste-design`; el detalle está en `diseno/aplicar_en_decks.md`.

- **Un solo eje.** Nunca dos escalas en la misma gráfica: dos medidas distintas van en dos gráficas.
- **El color por su función.** Magnitud en un solo tono de claro a oscuro; identidad en colores de serie en orden fijo; énfasis con uno en color y el resto en gris. Nunca un arcoíris.
- **Marcas finas.** Columnas y barras con el extremo del dato redondeado y la base recta; líneas de 2 pt; puntos de al menos 8 px con anillo del color del fondo; 2 px de separación entre partes.
- **Texto en tinta, nunca en el color del dato.** La identidad la da la muestra de color al lado del texto. Dentro de un relleno, blanco o casi negro según el contraste.
- **Rótulos con medida.** Un valor dentro de una barra solo si cabe; si no, va afuera. Nada se sale de su caja: los nombres largos se recortan con "…".
- **Rejilla en línea fina y sólida**, nunca punteada.
- **Leyenda** cuando hay dos o más series; con una sola, el rótulo ya dice qué es.
- **Sin adornos:** sin 3D, brillos, texto en degradado, sombras de color ni emojis como íconos. Los íconos se dibujan.
- **Sin datos inventados.** Si falta un dato, no se dibuja una gráfica que lo sugiera.
- **La marca del cliente manda.** El kit toma sus colores y fuentes. Cambiar la gráfica que un cliente ya usa pasa por el criterio de valor de bob (`marca/references/criterio_de_valor.md`).

## 5. Carrusel de diseños y votos del usuario

`graficas/carrusel/catalogo_graficas.html` muestra 152 diseños dibujados con las mismas piezas que el kit, con voto de pulgar arriba y abajo. Está publicado como artifact privado del usuario: (artifact privado del usuario). Los votos están en su base de datos, colección `votos` (un documento por diseño: `voto` "si" o "no", `nombre`, `familia`); se leen con la herramienta `ArtifactData` (`action: "list"`, `collection: "votos"`).

**Resultado de la votación (nov/2026): 142 aprobados y 10 rechazados.** La lista completa está en `graficas/carrusel/votos.json`. Rechazados, no los propongas: columnas con tapa (#006), barras con el nombre arriba (#017; por eso `barras` pone el nombre a la izquierda), barras con bloque numerado (#022), puntos por persona (#089), crestas con rango central (#093), Sankey en fondo claro y oscuro (#109, #150), cifras con píldora de variación (#127), semáforo de indicadores en fondo claro (#128; en fondo oscuro, #152, sí le gustó) y tarjetas de ranking (#129).

Úsalos para decidir qué diseños pasan al kit de PowerPoint: primero los que tienen "si"; los de "no" no se proponen. Para portar uno, copia su lógica de la función del carrusel (mismos nombres: `columnas`, `barras`, `cascada`, `sankey`...) a un método de `Graficas` y agrégalo a la galería y al peor caso.

Estado en PowerPoint (nov/2026, `graficas/catalogo.json`): 51 diseños implementados, 2 equivalentes, 6 parciales, 23 variantes de estilo o paleta que no necesitan código propio, 60 aprobados por portar y 10 rechazados. En la v1.1 se portaron apiladas, divergentes, cascada, bala, pendiente, histograma, dispersión, gantt y las líneas de referencia de columnas. Pendientes de prioridad alta: escala de satisfacción (likert), área apilada, paneles pequeños, barras en espejo, tabla con barras, línea con una serie resaltada, lista de medidores y más estilos de cifra. Al portar uno, actualiza `clasificar()` en `construir_catalogo.py` y vuelve a generar el JSON.

## 6. Pruebas: galería y peor caso

```bash
python graficas/demo/demo_graficas.py --png                                   # galería de 15 diapositivas
python graficas/demo/demo_graficas.py --primario 3554B0 --acento E8664D --png  # probar la marca de un cliente
python graficas/demo/peor_caso_graficas.py    # al límite, vacío, todo en 1, idiomas, monedas, negativos, huecos y bajo contraste
python revision/scripts/lint_pptx.py graficas/galeria/galeria_graficas.pptx --perfil canaletto
```

Salen en `graficas/galeria/` (PPTX, una imagen por diapositiva y la hoja de contactos). Corre las tres cada vez que cambies `graficas.py` y mira las imágenes: nada debe salirse de su caja, encimarse ni romperse. Las pruebas automáticas del repositorio (`tests/test_graficas.py`) repiten los casos extremos sin render.
