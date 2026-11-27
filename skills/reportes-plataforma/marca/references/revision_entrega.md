# Revisión antes de enviar al cliente

Corre `scripts/revisar_entrega.py <deck> --mes <Mes> --excel <LLENO.xlsx> --png` y luego repasa esta lista. Un reporte está **listo para enviar** solo si todo queda en ✓. Si queda algo abierto, se dice explícitamente qué falta y quién lo decide.

## Archivos
- [ ] El PPTX y el Excel `_LLENO` del mes están en la carpeta del cliente, con el nombre de siempre y sin `_BORRADOR`.
- [ ] Los dos abren: el PowerPoint exporta todas las diapositivas y el Excel recalcula sin `#REF!`, `#DIV/0!` ni `#N/A`.
- [ ] No quedaron versiones viejas que se puedan confundir (`_diseno_anterior` está bien si el nombre lo dice).
- [ ] **Ediciones del usuario:** si `revisar_entrega.py` dice "Guardado por última vez en PowerPoint por …", el usuario lo editó a mano. En sept/2026 quitó la diapositiva de metodología de Cliente G y cambió un título de Cliente E. **No lo regeneres:** corrige en el archivo con python-pptx (antes guarda una copia en `_reporte/`) o pregunta. Lleva el cambio al generador para los meses siguientes.
- [ ] Nombres de hoja del Excel de 31 caracteres o menos. Excel no abre el libro si hay uno más largo: "Detalle Finalizaciones Septiembre" tiene 33. El motor ya abrevia el mes con `rm.util.nombre_hoja`.
- [ ] **Informe de lanzamiento (Cliente H):** en lugar del `_LLENO` van el deck, el Markdown y el anexo en Excel. Los tres salen del mismo JSON y las cifras coinciden.
- [ ] **Excel con fórmulas recalculado.** En Windows, `recalc.py` de la skill xlsx falla (`socket.AF_UNIX`). Recalcula con Excel por COM (PowerShell: `Excel.Application` → `Workbooks.Open` → `CalculateFull()` → `Save()`) y verifica los valores con openpyxl `data_only=True`.

## Datos
- [ ] Usuarios registrados: dato del usuario o de "Visión general". Si salió del export y el usuario no lo confirmó, se pregunta.
- [ ] Solo cuentan las finalizaciones con fecha del mes.
- [ ] El comparativo usa la base correcta del mes anterior y está explicado si difiere de lo publicado. Ejemplo: horas recalculadas porque se ignoraban los días ("1d 2h").
- [ ] Las cifras del deck coinciden con el Excel: registrados, activos, nuevos, completados, horas y horas por usuario (el mismo denominador en S4, S5 y el deck; la etiqueta de S4 A5 dice cuál es).
- [ ] Las etiquetas dicen lo que mide el dato. Las horas son el tiempo acumulado de los cursos **terminados** en el mes, no "horas usadas en el mes".
- [ ] La columna de instrucciones del Excel (S1, S4) dice cómo se calculó cada valor. No quedan textos de la plantilla como "Ingresar si TalentLMS lo reporta directamente" o "Cantidad de usuarios con Time Spent > 0" (oct/2026: Cliente D y Cliente G).
- [ ] Reglas del cliente:
  - Cliente G: sin Points y sin cuentas de prueba.
  - Cliente C: licencias 150.
  - Cliente A: Reporte General para fechar finalizaciones.
  - Cliente E: solo alumnos.
  - Cliente H (TalentCards): base del detalle (190), sin la cuenta "Soporte la empresa"; país por código telefónico; nota final y nota al primer intento.

## Contenido
- [ ] S7: máximo 2 ítems, con cifra exacta y sin causas inventadas. En un informe de lanzamiento, el número de recomendaciones que pidió el usuario.
- [ ] No hay textos de otro mes ni marcadores ("None", "nan", "BORRADOR", "New course").
- [ ] Los meses mencionados que no son el del reporte son comparativos a propósito.
- [ ] Toda afirmación sobre funciones de TalentLMS está verificada.

## Texto (ver `texto.md`)
- [ ] Ningún panel ni nota repite una cifra que ya está en una tarjeta o tabla de la misma diapositiva.
- [ ] Ninguna nota explica por qué se dibujó o calculó así algo (eso va en el pie de 8 pt o en el Excel).
- [ ] Cada panel de lectura trae una causa, una decisión o una advertencia, en 2 líneas como máximo.
- [ ] Máximo 3 diapositivas con panel de lectura; las demás van solo con dato y gráfico.
- [ ] Ningún subtítulo de tarjeta repite su rótulo.

## Diseño
- [ ] Ningún texto se sale de su caja ni toca el pie.
- [ ] Ninguna tarjeta ni panel pasa el margen derecho (9.55 in).
- [ ] Logo, colores y fuentes son los acordados con el usuario para ese cliente.
- [ ] Numeración "n / N" correcta y el mes correcto en portada y pie.

- [ ] Se aplicó la revisión de diseño sobre los PNG (`impeccable`, `apple-design` y peor caso de `break-ui`, como dice `diseno/aplicar_en_decks.md`); es obligatoria en cada reporte.

## Agentes (ver `criterio_de_valor.md`)
- [ ] **bob** revisó el deck de este cliente este mes (una vez, con la hoja de contactos y las alertas) y se aplicó lo que marcó como CAMBIAR o QUITAR TEXTO.
- [ ] **max** dio LISTO o LISTO CON AVISOS con los cambios de bob ya hechos (una vez por cliente).

## Al entregar
Lista por cliente: ✓ listo, o ⚠ falta X (con la ruta del archivo). Agrupa al final lo que necesita respuesta del usuario.
- Si un anexo trae nombres y teléfonos (pendientes, cuadro de honor), dilo: es de uso interno y conviene no reenviarlo tal cual.
- No publiques el informe como página web ni lo subas a otro servicio sin que el usuario lo pida: lleva la marca del cliente y datos internos.
