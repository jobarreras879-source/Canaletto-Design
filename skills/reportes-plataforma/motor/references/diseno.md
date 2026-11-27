# Sistema de diseño del deck genérico

**Importante:** los clientes con línea de marca propia usan su tema en `temas/<id>.py`, y ese diseño **no se toca**. Lo que describe este archivo es el diseño genérico, que solo se usa con clientes nuevos que todavía no tienen línea de marca, o con `--generico` a pedido del usuario.

El diseño genérico está en `scripts/rm/componentes.py` (paleta y componentes) y `scripts/rm/deck.py` (diapositivas). No edites un PPTX a mano para "arreglar" un mes: corrige el generador (o el tema) o el `hallazgos_<mes>.json` y vuelve a generar.

## Principios (vienen de las skills `pptx`, `dataviz` y `design:design-critique`; las gráficas nuevas siguen `graficas/catalogo.md`)

- **Sándwich**: portada y cierre sobre el color primario del cliente; las diapositivas de contenido van sobre un fondo claro derivado del primario.
- **Un solo motivo visual**: el ícono dentro de un círculo del color de acento. El glifo va blanco si alcanza 3:1 de contraste; si no (acentos claros como el amarillo de Cliente I), va oscuro.
- **Cosas prohibidas**: líneas bajo los títulos, franjas de color en el borde de las tarjetas y barras de encabezado o pie a todo el ancho. Se leen como relleno hecho por IA. Las tarjetas se separan con fondo blanco y borde fino.
- **Títulos que dicen algo**: el título por defecto es descriptivo. Con `titulares` en el JSON se pone la conclusión ("Entró más gente, pero se terminaron menos cursos"). Máximo unos 52 caracteres; si es más largo, el motor baja a 24 pt.
- **El color tiene función**:
  - El acento es la serie de datos y la identidad.
  - Verde y rojo se reservan para "subió/bajó" y siempre van con flecha y texto, nunca solo color.
  - Los números y etiquetas van en tintas de texto, no en el color de la serie.
- **Gráficas nativas de PowerPoint** (editables): barras horizontales sin cuadrícula, con valor al final de cada barra y la primera categoría arriba. Máximo 8 barras por gráfica, con el nombre del curso recortado con "…".
- **Nunca dos escalas en una gráfica.** Por eso el comparativo es una tabla con chips de variación y no una gráfica agrupada.
- **Calibri** en todo el deck: se ve igual en cualquier PowerPoint.

## Paleta por cliente (`clientes/<id>.json` → `colores`)

| Clave | Uso |
|---|---|
| `primario` | Fondo de portada y cierre, títulos (oscurecido hasta 7:1 si hace falta) y fondo claro derivado |
| `acento` | Círculos de los íconos, barras, puntos de las lecturas, insignias del top 3 |
| `destacado` | Reservado para variantes; si falta, se usa el acento |

Los demás tonos (bordes, pistas, fondo de lecturas, acento legible sobre el primario) se **derivan solos**. Para un cliente nuevo basta con dos colores de su marca: el oscuro dominante y el de acento.

## Diapositivas (en orden)

1. Portada: marca, mes, 3 cifras e ilustración.
2. Resumen: 6 tarjetas con variación contra el mes anterior.
3. Actividad: embudo registro → ingreso → finalización, cifras de apoyo y lectura.
4. Progreso: 4 mini tarjetas, top 8 cursos por finalizaciones y lectura.
5. Top 10 usuarios y top 10 cursos.
6. Horas: 4 mini tarjetas, top 8 cursos por horas y lectura.
7. Comparativo contra el mes anterior (tabla con chips).
8. Notas: solo si hay notas del mes.
9. Hallazgos: solo si hay `hallazgos_<mes>.json`; una sola diapositiva.
10. Cierre.

## Recursos gráficos propios (`scripts/rm/recursos.py`)

- **17 íconos** dibujados con Pillow, sin licencias de terceros: usuarios, usuario_nuevo, entrar, libro, check, reloj, trofeo, grafica, foco, bandera, alerta, portapapeles, tendencia, estrella, lupa, calendario y meta. `python scripts/reporte.py iconos` genera una hoja para verlos todos. Se cachean por color en `assets/generados/<cliente>/`.
- **Ilustración "Constancia medida"** (filosofía en `filosofia_visual.md`): una retícula de puntos donde cada punto es una persona, con anillos de medición.
  - **Sale de los datos del mes**: el arco exterior es la adopción, el interior es la proporción de activos que finalizaron algo y los puntos encendidos siguen a la adopción.
  - Cada portada es distinta, y quien conoce el reporte la puede "leer".
- Para agregar un ícono: escribe una función `_g_<nombre>(d)` en `recursos.py`, que dibuje en blanco sobre un lienzo de 1024×1024, regístrala en `GLIFOS` y revisa la hoja de íconos.

## Revisión visual (obligatoria antes de entregar)

`python scripts/reporte.py revisar <cliente> <mes>` exporta cada diapositiva a PNG con el PowerPoint instalado y arma una `hoja_de_contactos.png`. Revisa primero la hoja completa y luego, a tamaño completo, cualquier diapositiva con texto propio (lecturas, hallazgos, titulares). Qué buscar:

- Texto que se sale de su caja o se encima con otra cosa. Es lo más común y se arregla acortando el texto en el JSON.
- Viñetas de lectura que no aparecen porque no cupieron: el motor corta las que no caben.
- Nombres de curso recortados que ya no se entienden.
