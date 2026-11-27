# Sistema de diseño de Canaletto

Reglas compartidas por todos los entregables: presentaciones, reportes, dashboards y gráficas. Son principios destilados de las guías de `diseno/` (impeccable, apple-design, break-ui, emil-design-eng, taste-design), de la skill `dataviz` y de `texto/humanizar-texto`, adaptados a documentos de datos para empresas. Lee este archivo una vez por tarea con parte visual; las guías completas solo cuando un caso lo pida (ver `diseno/aplicar_en_decks.md`).

**Orden cuando dos reglas chocan:** lo que pida el usuario → la marca del cliente (su perfil de tokens) → este sistema → las guías externas. Las reglas no son absolutas: una excepción se acepta si la identidad, el contexto o el objetivo la justifican, y se dice cuál es.

## Contenido
1. Principio
2. Jerarquía y composición
3. Retícula, márgenes y alineación
4. Tipografía
5. Color y contraste
6. Densidad de información
7. Gráficas y visualización de datos
8. Iconografía e imágenes
9. Patrones genéricos que se evitan
10. Accesibilidad
11. Consistencia
12. Texto
13. Fuentes y licencias

## 1. Principio

Cada diapositiva o panel responde una pregunta y su título dice la respuesta ("Octubre cerró 2.4% sobre la meta", no "Ventas"). Diseñar es decidir qué se ve primero, qué se compara con qué y qué se quita. Simplicidad no es minimalismo: es que no sobre nada y no falte lo que hace falta para entender (apple-design §16).

## 2. Jerarquía y composición

- **Un punto de entrada por vista.** Lo que importa va arriba a la izquierda o es lo más grande. Si dos cosas compiten, una baja de tamaño o de color.
- **Tres niveles bastan:** título (conclusión), contenido (gráfica o cifras) y apoyo (rótulos, notas, fuente).
- **Agrupar por cercanía:** dentro de un grupo, poco espacio; entre grupos, el doble o más. Más aire arriba de un título que abajo.
- **Variar la composición** a lo largo de un deck (catálogo en `presentaciones/composiciones.md`): tres diapositivas seguidas con la misma estructura cansan y esconden lo importante.
- **El espacio vacío tiene que tener intención:** aire alrededor de una cifra héroe sí; media diapositiva vacía porque faltó contenido, no (mejor una composición más compacta).

## 3. Retícula, márgenes y alineación

- Lienzo de 10 × 5.625 in (16:9). Márgenes laterales de 0.45 in; título desde y = 0.3; pie en y = 5.27. El perfil de marca puede cambiarlos (`espaciado`).
- Retícula de 12 columnas con medianil de 0.2 in; paso base de 0.08 in para espacios internos.
- Todo borde izquierdo coincide con otro o está claramente separado: dos bordes a menos de 0.06 in parecen un descuido (lo marca `revision/scripts/lint_pptx.py`).
- Nada se sale de su caja ni del lienzo, salvo fondos y fotos a sangre decididos a propósito.

## 4. Tipografía

- Solo fuentes que vienen con Windows y Office en entregables que el cliente abre en su equipo (lista en `nucleo/scripts/marca.py`, equivalencias en `marca/references/sistema_visual.md`). En HTML se puede usar la fuente web de la marca.
- Escala del perfil (por defecto): portada 34, título 20, subtítulo 13, texto 11, rótulo 9, nota 8 pt; cifras héroe de 30 a 44 pt. **Nunca menos de 7 pt**, ni siquiera en notas; 8 pt o más en lo que se lee proyectado.
- La misma función lleva siempre el mismo tamaño y peso. Jerarquía por peso y tamaño, no por color.
- Tracking de −0.02 em en cifras y títulos de 20 pt o más (apple-design §15). El kit lo aplica solo.
- Cifras en la variante semibold; números tabulares cuando van en columna.

## 5. Color y contraste

- El color sale del perfil de marca (`nucleo/tokens/` o `<proyecto>/marcas/`); nunca se inventa. De 3 a 5 tokens con nombre: primario, acento, fondo, superficie y tinta.
- **El color por su función:** magnitud en un solo tono de claro a oscuro; identidad en colores de serie en orden fijo; énfasis con uno en color y el resto en gris; estado (bueno o malo) solo para variaciones y siempre con flecha y texto.
- Contraste mínimo: texto 4.5:1 (3:1 a partir de 20 pt); marcas de gráfica 3:1 contra el fondo (WCAG 1.4.11). `marca.py validar` lo revisa.
- Sin negro puro (#000000) en texto ni fondos: tintas tintadas con el tono de la marca.
- Fondo oscuro: tintas, pistas y rejilla se recalculan (paleta con `fondo` oscuro); no se invierte la paleta clara.

## 6. Densidad de información

- **Dashboard:** hasta 4 KPI (ejecutivo) o 5 (operativo) y hasta 3 paneles por vista (`dashboards/guia.md`).
- **Diapositiva de reporte:** una idea, poco texto (≈90 palabras como máximo, contando rótulos de prosa), como mucho un panel de lectura de 2–3 líneas.
- Un indicador sin contexto no se muestra: toda cifra lleva periodo de comparación, meta o referencia, o se dice que no la hay.
- Si no cabe, se parte en dos vistas. Nunca se encoge la letra por debajo de la escala para que quepa.

## 7. Gráficas y visualización de datos

Resumen de `dataviz` y del catálogo (`graficas/catalogo.md`, `graficas/catalogo.json`):

- La forma la decide el trabajo del dato (comparar, tendencia, composición...): usa `graficas/scripts/selector.py`. A veces la respuesta es una cifra, no una gráfica.
- **Un solo eje.** Dos medidas distintas van en dos gráficas.
- Marcas finas: extremo del dato redondeado y base recta; líneas de 2 pt; puntos de 8 px o más con anillo del color del fondo; 2 px de separación entre partes.
- Rejilla fina y sólida, nunca punteada. Leyenda con 2 series o más; con una sola, el título ya dice qué es.
- Texto en tinta, nunca en el color del dato. Valores dentro de una barra solo si caben.
- Columnas y barras empiezan en cero. Si una escala no empieza en cero (cascada de cambios chicos), se escribe en la gráfica.
- Nativas y editables (formas de PowerPoint) siempre que el formato lo permita; una gráfica como imagen solo cuando no hay alternativa (mapa), y con la tabla al lado.
- **Nunca se inventan datos:** un null se marca "s/d" o corta la línea; no se rellena con cero ni se interpola.

## 8. Iconografía e imágenes

- Una sola familia de íconos por entregable, dibujados (formas) o de la marca. Sin emojis como íconos (taste-design).
- Fotos solo si aportan contexto real (el producto, el lugar); nunca fotos de banco genéricas para decorar. Siempre nítidas y con crédito si son de un banco libre.
- El logo en buena resolución, sobre pastilla si su color no se lee en el fondo.

## 9. Patrones genéricos que se evitan

Son los vicios que delatan un diseño hecho sin decidir (impeccable, taste-design). Se evitan salvo que la marca o el objetivo los justifiquen:

| Vicio | En su lugar |
|---|---|
| Tarjetas para todo, con sombra y borde | Agrupar con aire y un filete; tarjetas solo para KPI |
| Degradados decorativos y texto en degradado | Color plano; degradado solo como lavado de área bajo una línea |
| Sombras exageradas, brillos, 3D | Sin sombra o una muy suave si la marca la usa |
| Elementos decorativos sin función (blobs, ondas, íconos de relleno) | Un elemento distintivo de la marca, repetido con intención |
| Muchos colores o un arcoíris | Primario + acento + grises; más colores solo para series validadas |
| La misma composición en cada diapositiva | Alternar composiciones del catálogo |
| Tipografía sin jerarquía (todo del mismo tamaño o todo en negrita) | Tres niveles claros |
| KPI sin periodo ni meta | Cifra + variación con periodo nombrado |
| Gráficas difíciles (doble eje, pastel de 8 partes, 3D) | La forma que da el selector |
| Etiquetas "SLIDE 01", "MÉTRICAS // 2026", numerar secciones | Títulos que dicen la conclusión |
| Nombres de relleno ("Acme", "John Doe") y datos inventados | Datos reales o, en demos, ficticios y marcados como tales |

## 10. Accesibilidad

- Contraste del §5. La identidad de una serie nunca depende solo del color: leyenda, rótulo directo o forma.
- Variaciones con flecha dibujada y texto ("▲ 7% vs septiembre"), no solo verde o rojo.
- Paletas de serie validadas para daltonismo con `validate_palette.js` de dataviz.
- Orden de lectura lógico: título, contenido, notas. Textos alternativos en imágenes cuando el formato los admite.
- Tamaños mínimos del §4.

## 11. Consistencia

- Los mismos tokens en todo el entregable: radios, grosores, separaciones, colores y escala tipográfica salen del perfil.
- Un mismo dato se escribe igual en todas partes (formato de número, unidad, nombre del periodo).
- Cada cliente conserva su línea de marca: no se unifican diseños entre clientes ni se cambian por gusto (`marca/references/criterio_de_valor.md`).

## 12. Texto

- Español directo, frases cortas, sin muletillas ("cabe destacar", "se observa que") ni patrones de texto de IA (`texto/humanizar-texto/guia.md`, revisor `texto/revisar_textos.py`).
- El texto dice lo que la gráfica no muestra: una causa, una decisión o una advertencia. No repite cifras ni explica cómo se dibujó.
- Si no se sabe la causa, se describe el dato sin inventarla.

## 13. Fuentes y licencias

| Origen | Qué se tomó | Licencia |
|---|---|---|
| impeccable (pbakaus) | Mínimo de calidad, vicios, pasada final | Apache-2.0 |
| emilkowalski/skills: apple-design, break-ui, emil-design-eng | Tipografía y principios; peor caso; pulido | MIT |
| google-labs-code/stitch-skills: taste-design | Vetos | Apache-2.0 |
| dataviz (Anthropic, se instala aparte) | Forma, color por función, marcas, validador | No se copia: se cita |
| humanizar-texto | Patrones de texto de IA | Del autor |

Las copias completas, con su licencia y versión, están en `diseno/` (`diseno/FUENTES.md`). Este archivo no reemplaza sus licencias: resume principios con atribución.
