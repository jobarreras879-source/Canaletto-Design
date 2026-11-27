# Sistema visual de los decks de marca

## Formato
- 16:9 de 10 × 5.625 in (`Kit.presentacion()`).
- Área útil de 0.45 a 9.55 en x. El título va entre 0.2 y 1.15 en y, el contenido entre 1.3 y 5.15, y el pie en 5.27–5.45.
- Para filas de tarjetas, calcula las posiciones con `fila_de_tarjetas(n)`. Así no se pasan del margen derecho, un error que traían Cliente B y Cliente I.

## Color
- **Tokens:** de 3 a 5 con nombre de marca, más neutros (tinta, gris, línea, fondo suave). Defínelos como constantes al inicio del generador.
- **Origen:** si el usuario da la captura de *Temas* de su TalentLMS, esos colores mandan:

  | Campo del tema | Uso en el deck |
  |---|---|
  | Primario / Barra lateral | Franja vertical izquierda y encabezados de tabla |
  | Botones | Píldoras, etiquetas y la caja de META |
  | Fondo / Barra superior | Fondo de las diapositivas |

- **Colores del logo** (cromáticos, cian, etc.): solo como acento o filete, nunca para codificar datos.
- **Series de datos:** cuando una gráfica necesita dos o más colores de serie, valídalos con el script de la skill `dataviz` (`node scripts/validate_palette.js "#hex,#hex" --mode light`). No lo decidas a ojo.
  - En Cliente H pasó el naranja #EF6600 con el azul de su web #0070AD.
  - El pizarra de marca #3D5057 falló como serie (muy oscuro y poco croma). Los oscuros de marca sirven como neutro o para destacar, no como serie.
  - Para un solo dato destacado, usa énfasis: un color para lo importante y neutro para el resto.
- **Semáforo para datos:**
  - Verde o color de marca: va bien (≥ 50%).
  - Amarillo: atención (30–49%).
  - Rojo suave #D96C4F: alerta (< 30%).
  - El rojo se usa poco: solo cifras críticas.

## Tipografía (solo fuentes que vienen con Windows y Office)

| Si la marca usa | Usa | Visto en |
|---|---|---|
| Futura / Futura Round | Century Gothic | Cliente I |
| Roboto Mono / monoespaciada | Consolas | Cliente C |
| Source Sans Pro, Open Sans, Lato, Manrope | Segoe UI / Segoe UI Semibold | Cliente E, Cliente G |
| Candara | Candara (sí viene con Windows) | Cliente I |
| Qanelas, Montserrat (geométricas) | Century Gothic en títulos y cifras; Segoe UI en el cuerpo | Cliente H |
| Sin dato | Calibri | Cliente B, Cliente A |

- Revisa en `C:\Windows\Fonts` si dudas.
- No instales fuentes en el equipo del usuario.
- Para las negritas con Segoe, usa la familia "Segoe UI Semibold" con bold=False (`Kit(fuente_negrita=...)`): se ve mejor que Segoe UI con bold.

## Elementos distintivos (uno por marca, en todas las diapositivas)
- **Cliente C (desde oct/2026):** el marco de su plataforma: barra lateral azul rey #0037AD con la estrella del logo, barra superior blanca con el logo y etiquetas en píldora amarilla #FDC500 como sus botones; Century Gothic (por Poppins) en títulos y cifras. Antes: fondo crema con retícula y estrellas.
- **Cliente I:** título ligero + PALABRA en bloque amarillo (`Kit.bloque_resaltado`), pato de sección arriba a la derecha y franja amarilla en portada y cierre.
- **Cliente E:** franja verde a la izquierda (`Kit.forma(s, 0, 0, 0.16, 5.625, VERDE)`) y píldora amarilla como etiqueta de sección.
- **Cliente B:** barra lateral roja, logo arriba a la derecha y filete de 6 colores bajo el título.
- **Cliente H:**
  - Fotos con corte diagonal y franja naranja en degradado junto al corte (`Kit.foto_diagonal`), tomado de las composiciones de cliente-h.com.
  - Pestaña en paralelogramo con degradado a la izquierda del título (`Kit.paralelogramo`).
  - Símbolo de la marca como marca de agua al 6–8% en los paneles oscuros (`Kit.marca_agua`).

## Patrones de diapositiva que funcionaron
- **Portada:** dividida en un lado de texto (logo, etiqueta con espaciado amplio, título grande, píldora con el mes) y un lado con foto o ilustración grande.
- **KPI:** 4 tarjetas redondeadas con número de 28–30 pt y etiqueta de 10.5 pt. El subtítulo de 8.5 pt es opcional: solo si aclara la base de la cifra, nunca si repite la etiqueta. Una tarjeta "de alerta" con fondo amarillo claro.
- **Tabla con barras:** encabezado del color primario, filas alternas en gris muy claro, y una columna de barra con el número al lado (`Kit.barra_pct`).
- **Panel de lectura:** caja de color suave con título y **2 líneas** de análisis (una causa, una decisión o una advertencia). Solo en las diapositivas que tengan algo así; ver `texto.md`. Si no hay nada que decir, se omite y el espacio se usa para el gráfico o la tabla.
- **Diapositiva de idea:** columna izquierda con LO QUE VIMOS (1 dato, en caja suave), LA IDEA (1 frase), CÓMO HACERLO (hasta 4 pasos de una línea, numerados en círculos) y META (píldora amarilla). Columna derecha con la captura enmarcada.
- **Cierre:** fondo del color de marca, "¡Gracias!" y la frase de la marca ("Formación SIN LÍMITES").
- **Tarjetas por país (Cliente H):** foto de la operación del cliente en ese país arriba, con corte diagonal; código en chip oscuro; nombre; cifra grande; barra de participación y fecha de arranque.
- **Mapa de calor (Cliente H):** celdas con rampa de un solo tono (claro → naranja medio) y el valor siempre en texto oscuro. El blanco sobre naranja medio queda cerca de 2.4:1 y no se lee. Al mejor de cada columna márcalo con borde: un punto encima se enciman con la esquina.
- **Gráficas a mano (Cliente H):** curvas acumuladas con el área entre ellas (`Kit.polilinea`), gráfica de pesas antes/después por pregunta y columnas por hora.
  - Las etiquetas de eventos (arranque de cada país) van arriba y escalonadas, con una línea vertical clara hasta el eje: abajo chocan con las curvas.
  - Marcadores con anillo del color del fondo (`Kit.punto`).

## Imágenes
- **Ilustraciones de marca** (SVG pasados a PNG): un pato de 0.9 in de alto por sección, alineado a la derecha.
- **Fotos:** usa `Kit.foto_cubierta` (recorte al hueco con foco) o `Kit.foto_diagonal` (corte en diagonal) y no las deformes.
  - `foto_diagonal` guarda JPG ya compuesto sobre el color del fondo, con bordes suavizados: el deck de Cliente H, con muchas fotos, pesó 1.9 MB.
  - Si una foto se ve borrosa al tamaño usado, el usuario prefiere una foto del tema tomada de internet (banco libre, con crédito) antes que estirarla.
  - Ojo con el texto incrustado en las fotos de la web (pies de foto en una esquina): recórtalo al preparar los recursos.
- **Capturas de producto:** `Kit.marco_captura` (la imagen entera dentro de un panel), con el crédito de origen.
- **Logos de baja resolución:** solo pequeños y sobre fondo blanco; si se ven mal, mejor sin logo.
- **Logo en JPG con fondo blanco:**
  - `preparar_marca.py transparente` le quita el fondo sin halos.
  - `preparar_marca.py oscuro --conservar <acento>` da la versión para fondo oscuro.
  - No uses un umbral de "casi blanco": deja bordes dentados.

## Errores de python-pptx ya vistos
- **Las gráficas muestran título solas:** pon `chart.has_title = False`.
- **BLOCK_ARC:** los ángulos van en grados × 0.6 en `adjustments` y el grosor como proporción.
- **Texto desbordado:** python-pptx no ajusta el texto. Para estimar, cuenta unos 0.5 em de ancho por carácter y 1.2 de alto de línea. Si no cabe, acorta el texto o agranda la caja.
- **Etiqueta y valor en la misma línea:** déjale ancho de sobra al valor; las cifras grandes como "1,151h 36m" ocupan más de lo que parece.
- **Archivo bloqueado (EBUSY o PermissionError):** PowerPoint o Excel lo tienen abierto. Espera o pide cerrarlo; no mates el proceso.
- **Líneas gruesas y con sombra:** el conector recto (`add_connector`) toma la sombra del tema y en el render se ve como una barra gris borrosa. Para filetes horizontales o verticales usa `Kit.filete`, que dibuja un rectángulo fino.
- **Encabezados con espaciado de letras (`spc`):** ocupan más ancho del que parece. En Cliente H, "USUARIOS" e "INICIARON" se pegaron. Deja al menos 0.15 in libres entre el final de un encabezado y la columna siguiente.
- **Nombres largos en tablas:** "Rep. Dominicana" a 9 pt en negrita mide unos 1.25 in. Reserva el ancho o usa la sigla.
- **Imágenes decorativas fuera de la diapositiva:** `revisar_entrega.py` las marca. Una marca de agua a sangre se puede dejar, pero es más limpio mantenerla dentro de los bordes.
- **`%` literal en textos con formato `%`:** "64% de" o "100%:" dentro de `'...' % (...)` rompe el generador (`TypeError`, `ValueError`). Escribe `%%` o usa f-strings.
