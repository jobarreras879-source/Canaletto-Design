# Reglas del reporte y definición de cada métrica

Fuente original: `<proyecto>\INSTRUCCIONES_REPORTES_TALENTLMS.md` más las decisiones que se tomaron en los reportes de agosto de 2026. Si algo de aquí choca con ese archivo, pregúntale al usuario cuál manda.

## Contenido
1. Archivos de entrada
2. Cómo se calcula cada métrica
3. Reglas fijas de S7 (hallazgos)
4. Lo que queda manual
5. Casos especiales ya vistos

---

## 1. Archivos de entrada (en la carpeta del mes, ej. `<proyecto>\Cliente A\Agosto`)

El motor los reconoce por su contenido, no por el nombre:

| Archivo | Para qué sirve | ¿Obligatorio? |
|---|---|---|
| **Informe general**: xlsx con las hojas "Visión general" y "Progreso de formación" (TalentLMS → Reports → exportar el informe "Progreso de formación"; a veces se llama `*_Training_progress_report.xlsx`) | Inscripciones con estado, **fecha de finalización** y horas. Usuarios registrados. | Muy recomendado |
| **Línea de tiempo** (csv con "Tipo de evento" y "Fecha") | Inicios de sesión, altas y certificados del mes | Sí |
| **Reporte personalizado** (csv/xlsx con Course + Status) | Notas ("Average score"). Si no hay informe general, se vuelve la fuente de las inscripciones. | Para S6 |
| **Plantilla** (`Plantilla_Reporte_TalentLMS_corregida.xlsx`, limpia) | Base del Excel | Si falta, se usa la copia de la skill |

La línea de tiempo del **mes anterior** se busca en la carpeta hermana (ej. `..\Julio`) para el comparativo. Si no está, los activos y nuevos del mes anterior se toman del Excel `_LLENO` de ese mes.

## 2. Cómo se calcula cada métrica

- **Finalizaciones del mes**: inscripciones cuya *Fecha de finalización* cae en el mes. El mes anterior se **recalcula con la misma fuente y el mismo criterio**, no se copia del reporte anterior, porque los reportes viejos usaban otros alcances.
- **En progreso / No iniciados**: estado actual de la inscripción, es decir, una foto al cierre del export y no algo exclusivo del mes. No tienen dato del mes anterior.
  - "Caducado - N%" con N > 0 cuenta como en progreso (incluye "Caducado - 100%", que venció sin finalizar). "Caducado" a secas cuenta como no iniciado.
  - "No aprobado" cuenta como en progreso.
- **Horas**: suma de la columna *Hora* de las finalizaciones fechadas del mes. Las horas de cursos a medias no se pueden fechar, así que se informan aparte y quedan fuera.
  - **Los días cuentan**: "1d 2h 14m" son 26.2 h. Los scripts de agosto ignoraban la "d", y por eso Cliente A agosto reportó 143 h cuando eran 167, y Cliente I 232 cuando eran 304.
  - Si una sola finalización pasa de 8 h, el motor avisa. Suele ser una sesión que quedó abierta. Se cuenta igual, pero conviene saberlo.
- **Usuarios que ingresaron (activos)**: correos distintos con evento "Iniciar sesión"/"Login" en el mes.
- **Inicios de sesión**: número de eventos de login. Dos logins de la misma persona en el mismo minuto son dos eventos; no se deduplican dentro de un archivo.
- **Usuarios nuevos**: número de eventos "Registro"/"Registration". El correo de esa fila es el del admin que dio de alta, así que **no se deduplica por correo**. El correo del usuario nuevo viene en la columna *Objeto* ("Nombre (correo)").
- **Usuarios registrados (C4)**: "Usuarios activos" de la hoja *Visión general*. **Nunca** se cuentan las filas de la hoja "Usuarios": es el padrón histórico con bajas (en Cliente I agosto daba 167 filas para 40 activos).
- **Cuadre**: completados + en progreso + no iniciados = total de inscripciones. Si no cuadra, hay un estado sin clasificar; no entregues hasta resolverlo.
- **Adopción**: activos / registrados.
- **Notas**: "Average score" del reporte personalizado, cruzado por (correo, curso) con las finalizaciones de cada mes.

## 3. Reglas fijas de S7 (hallazgos y recomendaciones)

- **Máximo 2 ítems en total**, contando hallazgos y recomendaciones juntos. Se cuentan celdas con texto, no filas. Una fila con hallazgo y recomendación ya son 2.
- La composición depende de los datos del mes: 2 hallazgos, 2 recomendaciones o 1 + 1. **1 + 1 no es el formato por defecto.**
  - Si el mes dejó dos cosas que el cliente necesita saber, van 2 hallazgos.
  - Si el cliente ya conoce el dato y lo que falta es qué hacer, van 2 recomendaciones.
  - No se rellena el otro lado solo por simetría.
- Es un máximo, no una cuota: mejor 1 ítem bueno que 2 de relleno. Si un dato no le aporta valor al cliente, no va.
- Si el análisis da más ítems, se eligen los de mayor impacto (normalmente prioridad Alta con una acción concreta) y el resto se descarta. No se mueve a otra hoja ni se agrega en letra chica.
- En el PPT es **una sola diapositiva**, y solo se dibuja la columna que tenga contenido. El motor ya lo hace así.
- Un buen hallazgo trae **el número exacto y lo que significa**. Por ejemplo: "202 de 706 finalizaciones (29%) fueron del curso de sismo, pero sus notas caen en solo dos valores: 80 o 100". Una frase genérica como "el uso bajó" no sirve.
- Una buena recomendación es **una acción concreta que el cliente puede hacer el próximo mes**, con su porqué.

## 4. Lo que queda manual

- **C4 sin informe general**: si no se exportó el informe general (Cliente D, Cliente C), C4 queda en blanco con la instrucción "LLENAR A MANO". El dato sale de TalentLMS → Reports → User Reports, sin filtro de fecha. Avísale al usuario.
- **Pestaña Resumen**: tiene fórmulas hacia las hojas S*. La fuente de verdad son las hojas de detalle.

## 5. Casos especiales ya vistos

| Caso | Qué hace el motor | Qué haces tú |
|---|---|---|
| El informe general es de otro cliente (Cliente C agosto traía el de Cliente G) | Lo descarta por dominio y avisa | Pedir el export correcto si hace falta C4 |
| Recambio de cohorte: adopción > 100% (Cliente I agosto: 52 ingresaron / 40 registrados) | Mide la adopción sobre la cohorte nueva (22 de 25 nuevos ingresaron = 88%), la pone en S1!C7 con la explicación y la usa en el deck | Explicar el recambio en una lectura o hallazgo si es relevante |
| Línea de tiempo con hora de 12 h ("11:58 PM", Cliente B) | La lee bien | — |
| Eventos en inglés en un mes y en español en otro | Reconoce ambos | — |
| Más cursos que filas en S2/S4 (Cliente A: 131) | Inserta filas, reubica "TOTALES" y ajusta los `SUM` | — |
| Plantilla con el encabezado del detalle de S4 perdido en la fila 1010 | Lo sube a la fila 10 | — |
| Excel o PPT abiertos al guardar (`PermissionError`) | Se detiene con un mensaje | Pedir al usuario que los cierre |
| Exportes de TalentCards (`live_aws_tcards_*.xlsx`, Cliente H oct/2026) | No los reconoce: no son de TalentLMS | Seguir `references/talentcards.md` con los scripts de Cliente H |
