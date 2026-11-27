# Texto en las diapositivas: poco, y solo lo que el gráfico no dice

El usuario rechazó los decks con mucho texto: paneles que repiten la cifra que ya se ve, y notas debajo de un gráfico que explican por qué se hizo así. Un deck de reporte se lee en 10 segundos por diapositiva. El diseño lleva el mensaje; el texto agrega solo lo que el diseño no puede mostrar.

## La prueba de cada texto

Antes de escribir cualquier texto, pregunta: **si lo quito, ¿el lector pierde algo que no puede ver en la diapositiva?**

- Si no pierde nada, se quita.
- Si pierde una causa, una decisión o una acción, se queda, y en una o dos líneas.

## Lo que no se escribe

| No escribas | Por qué sobra | Ejemplo a evitar (cifras inventadas; el patrón es el del texto por defecto de los temas) |
|---|---|---|
| La cifra en prosa, cuando ya está en una tarjeta o en la tabla | El lector ya la vio | "En septiembre hubo finalizaciones en 12 cursos (706 en total); 80 inscripciones quedaron en progreso y 14 sin iniciar" al lado de las tarjetas con 706, 80 y 14 |
| Cómo se calculó o por qué se dibujó así | Es metodología, no mensaje | "Horas de las inscripciones finalizadas en el mes (fecha exacta); las de cursos a medias no se pueden fechar y quedan fuera" |
| Qué es la figura ("La gráfica de barras muestra…") | La figura ya lo dice | "El gráfico compara los cursos por finalizaciones" |
| Subtítulo que repite el rótulo de la tarjeta | Doble rótulo | Tarjeta "Usuarios nuevos" con subtítulo "Altas del mes" |
| Resumen que reordena lo que dice el título | Redundante | Título "Adopción del 88%" y panel "El 88% de los registrados ingresó" |
| Frases de relleno: "cabe destacar", "es importante mencionar", "se observa que" | No dicen nada | — |
| Descripción del método | Va en una nota al pie de 8 pt o en la hoja de metodología del Excel, no en la diapositiva | — |

## Lo que sí se escribe

1. **Una causa que el lector no puede ver.** "Subió por la campaña de sismo, que cerró el 15" vale; "subió" no.
2. **Una decisión o acción concreta.** "Revisar el examen antes de la próxima campaña".
3. **Una advertencia que cambia cómo leer el dato.** "Incluye 22 cuentas de la cohorte nueva".

Si no hay ninguna de las tres, **la diapositiva va sin panel de texto**. Una diapositiva con tarjetas y una tabla, sin párrafo, está terminada.

## Límites

| Elemento | Máximo |
|---|---|
| Título de diapositiva | 6 a 8 palabras. Si es un mensaje ("Cuatro de cada diez no empezaron"), mejor que un rótulo ("Estado de inscripciones"). |
| Panel de lectura o nota de análisis | 2 líneas (unas 30 palabras). Ninguna diapositiva lleva más de un panel. |
| Subtítulo de tarjeta KPI | Solo si aclara algo que el rótulo no puede (la base de un porcentaje). Si no, sin subtítulo. |
| Rótulo de tarjeta | 1 a 3 palabras |
| Pie de gráfico | Fuente y alcance en una línea de 8 pt ("Fuente: informe general, finalizaciones de septiembre"). No explica. |
| Diapositiva de idea (crecimiento) | LO QUE VIMOS: 1 dato. LA IDEA: 1 frase. CÓMO HACERLO: máximo 4 pasos de una línea. META: 1 cifra. |
| Hallazgo o recomendación (S7) | Título de una línea, cuerpo de 2 frases con la cifra exacta, y la acción. |

## Cuántas diapositivas con panel de texto

De un deck mensual de ~10 diapositivas, **como máximo 3 llevan panel de lectura**: las que tienen una causa o un hallazgo que contar. Las demás se dejan con el dato y el gráfico.

## Cómo reescribir un texto largo

1. Subraya la cifra: ya está en la diapositiva, bórrala del texto.
2. Subraya la causa o la acción: esa es la frase que queda.
3. Si queda una frase sin causa ni acción, bórrala también.

Antes:
> En septiembre se registraron 706 finalizaciones en 12 cursos. El curso de sismo concentró 202 (29%) y el resto se repartió entre los demás. Las horas se calculan solo con cursos terminados.

Después:
> El curso de sismo concentró el 29% de las finalizaciones, pero casi todas las notas son 80 o 100: conviene revisar el examen.

## Regla para los generadores

- El texto por defecto de un panel (cuando el análisis no escribió nada) debe ser **vacío**, no un resumen de las cifras. Sin texto, el tema omite el panel o deja el espacio para un gráfico.
- Si un tema pinta un panel fijo que no puede omitirse, el texto por defecto es una frase corta de contexto, nunca una repetición de las tarjetas.
