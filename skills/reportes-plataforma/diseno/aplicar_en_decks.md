# Diseño en los decks: qué aplicar de cada guía

Las guías de esta carpeta están pensadas para interfaces web y móviles. En un PPTX se aplica su criterio, no sus herramientas. El usuario las pidió obligatorias en cada reporte (`impeccable` en nov/2026; `apple-design` y `break-ui` desde oct/2026).

Cuando chocan, manda en este orden: lo que pida el usuario, la marca del cliente, las reglas de esta skill y después estas guías. `impeccable` misma dice "The brief wins".

## Qué leer en cada reporte

| Guía | Qué leer | Qué se aplica al deck |
|---|---|---|
| `impeccable/` | `reference/craft-floor.md` y `reference/polish.md` (unas 1,700 palabras) | El mínimo de calidad, los vicios de diseño y la pasada final. Pulir no es rediseñar, igual que la regla de marca por cliente. |
| `emilkowalski/apple-design/guia.md` | §15 y §16 | §15, tipografía: tracking de -0.02 em (`spc` = -2 × tamaño en pt) en cifras y títulos de 20 pt o más, y jerarquía por peso y tamaño. §16, principios: simplicidad (no minimalismo) y oficio (cada espaciado y alineación es una decisión). |
| `emilkowalski/break-ui/guia.md` | El método; `CATALOG.md` si hace falta un caso | El peor caso (ver abajo). |
| `emilkowalski/emil-design-eng/guia.md` | Solo lo de pulido estático | Alineaciones, espaciados y detalles que hacen que el reporte se vea terminado. Max lo usa como aviso, nunca como bloqueo. |
| `stitch-skills/plugins/stitch-utilities/skills/taste-design/guia.md` | La lista de vetos (sección 9) | Sin emojis, sin negro puro (#000000), sin brillos de neón, sin texto en degradado, sin datos ni métricas inventadas, sin nombres genéricos ("Acme", "John Doe"), sin rótulos tipo "MÉTRICAS // 2026" y sin frases de relleno. |
| Skill `dataviz` (instalada aparte) | Su SKILL.md y `references/anti-patterns.md` antes de dibujar una gráfica | Las reglas de gráficas resumidas en `graficas/catalogo.md` y el validador de paletas. |

Solo en un **rediseño** pedido por el usuario agrega, según el caso, `impeccable/reference/typeset.md`, `layout.md` o `colorize.md`. `critique.md` son 7,000 palabras: léelo únicamente si el usuario pide una crítica a fondo.

## Qué se revisa en el deck

Se mira sobre los PNG de `reporte.py revisar`, todo en una sola pasada:

| Punto | Qué comprobar |
|---|---|
| Contraste | Texto pequeño ≥ 4.5:1 y texto grande (20 pt o más) ≥ 3:1. Sobre fondos de color, el texto secundario no va en gris. |
| Espaciado | Grupos apretados y separación amplia entre grupos; más aire arriba de un título que abajo. |
| Tipografía | La misma función lleva siempre el mismo tamaño y peso; escalones claros; el texto real cabe. |
| Consistencia | Una familia de íconos, mismos radios y alineación óptica en toda la presentación. |
| Vicios | Sin etiqueta sobre el título ("SLIDE 01"), sin numerar secciones, sin texto en degradado, sin borde de color a un lado de las tarjetas, sin emoji como íconos. |
| Gráficas | Las reglas de `graficas/catalogo.md`: un solo eje, color por su función, texto en tinta, nada que se salga de su caja. |
| Contenido | Texto largo, vacío y de un solo dato: lo cubre el peor caso. |
| Cobertura | Todo lo que el reporte debe mostrar se encuentra en segundos. |

Los problemas se corrigen en el generador o en el JSON de hallazgos, y el cambio pasa por el criterio de valor de bob (`marca/references/criterio_de_valor.md`). La revisión no se escribe en el deck.

## Peor caso (método de break-ui)

Los datos de peor caso entran por el mismo punto que los reales (la función de métricas o el JSON, nunca el PPTX), en tres escenarios:

- al límite: cifras de 4 a 6 dígitos, nombres y cursos largos, más de 100 cursos, más de 16 cursos con nota;
- vacío: 0 finalizaciones;
- todo en 1: plurales como "1 días".

Exporta a PNG, lista lo que se rompió y corrígelo en el generador. Córrelo siempre que crees o cambies un generador o tema; en un mes sin cambios basta con revisar si los datos del mes caen en alguno de esos escenarios. Ejemplos: `Aquacorp\Octubre\peor_caso_octubre.py` y `graficas/demo/peor_caso_graficas.py`.

## Qué no aplica a un PPTX

- No corras el lanzador de impeccable (`scripts/impeccable context`), ni `detect`, ni `live`: analizan archivos web y el primero puede descargar un binario. Esta copia ni siquiera trae `scripts/`. Tampoco crees `PRODUCT.md` ni `DESIGN.md` para un deck.
- Movimiento, gestos, estados de interacción, teclado y diseño responsivo no aplican.
- De `stitch-skills/` solo aplica `taste-design` (vetos). El resto sirve para generar pantallas con Google Stitch o código web; `design-md` se usa únicamente si el usuario pide documentar la línea de un cliente como DESIGN.md.
- De `emilkowalski/` solo aplican las tres guías de la tabla y, como consulta, `ui-cheatsheet.md`. Las demás (animate, gestures, mobile-native, write-swift, ask-sonner...) son de web y apps.

## Choques ya conocidos

| La guía dice | En los reportes se hace |
|---|---|
| La fuente instalada más parecida es un fallo; usa una propia (impeccable); Geist o Satoshi (taste-design) | Solo fuentes de Windows y Office, porque el cliente abre el PPTX en su equipo (`marca/references/sistema_visual.md`) |
| Evita las tarjetas iguales de ícono y texto, y el formato de cifra grande con rótulo | Se conservan las tarjetas KPI: son el formato de estos reportes y el cliente busca ahí sus cifras |
| "Finish the job", "when torn, commit" | No rediseñes por iniciativa propia: cada cliente conserva su línea de marca y bob decide qué vale la pena |
| Anillos y minilíneas como relleno son un vicio | Se usan solo con un dato real (adopción, tendencia de 6 meses) y uno por diapositiva |
| Máximo un color de acento (taste-design) | La marca del cliente define sus colores; dos colores de serie validados están bien |
