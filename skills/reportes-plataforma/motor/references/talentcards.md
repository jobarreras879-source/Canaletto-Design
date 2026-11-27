# TalentCards e informes de lanzamiento (caso Cliente H, octubre de 2026)

Lee esto cuando en la carpeta haya archivos `live_aws_tcards_*.xlsx`, cuando el cliente sea Cliente H o cuando el usuario pida un informe que no es el mensual (lanzamiento, cierre, por país). El motor `reporte.py` solo entiende exportes de TalentLMS, así que nada de esto pasa por él.

## Contenido
1. Cómo reconocer los exportes de TalentCards
2. Trampas al leerlos
3. Métricas y criterios
4. El informe de lanzamiento: estructura y entregables
5. Flujo con los scripts de Cliente H
6. Tropiezos ya vistos

---

## 1. Cómo reconocer los exportes

TalentCards es la app de microaprendizaje de Epignosis: el contenido se organiza en **sets** de cards con quizzes. Cada set se exporta como `live_aws_tcards_s_A_<uuid>.xlsx` ("Progress report for set"). El título del set está dentro del archivo, no en el nombre.

| Hoja | Qué trae |
|---|---|
| `Overview` | B2 "Progress report for set…" y G2 la fecha del exporte (MM/DD/AAAA). B3, el nombre del set. Fila 6: "N users", completion rate, cards, quizzes, polls y surveys. Fila 10, encabezados: *User name, User email, Progress, Leaderboard points, Started, Completed*. Datos desde la fila 11. Los vacíos vienen como "—". |
| Una por quiz (`Quiz`, `Quiz 1`…) | Fila 2: *User* · teléfono o correo · *Question 1..N* · *Score* · *Attempted on*. Fila 3: el texto de cada pregunta. Datos desde la fila 4. La **última fila no es un intento**: trae "% answered correctly (successful attempts)" por pregunta y "Average score: X%". Sáltala. |

- *User email* puede traer el **teléfono** cuando los usuarios entran con su número (en Cliente H, todos). De ahí sale el país.
- Si el usuario dejó un consolidado propio (en Cliente H, "Reporte de Cierre.xlsx" con las hojas *Consolidado* y *Mapa de quizzes*), crúzalo contra tu cálculo. En Cliente H coincidieron las notas de las 157 personas evaluadas, y la única diferencia era la cuenta de soporte (ver §2).

## 2. Trampas al leerlos

- **Filas sin nombre = reintentos.** En las hojas de quiz, una fila sin usuario es otro intento de la persona de la fila con nombre anterior: el exporte ordena por nombre y luego por intento. Ordena los intentos por fecha antes de tomar el primero o el último.
- **El encabezado cuenta más usuarios que el detalle.** En Cliente H decía "192 users" y el detalle traía 190. La diferencia eran cuentas de soporte o administración. La base es el detalle, y los intentos de cuentas que no están en el Overview se excluyen. En Cliente H era "Soporte la empresa" (soporte@ejemplo.com), la cuenta de soporte de la empresa del usuario. Esa cuenta también aparece como fila en el "Reporte de Cierre". Las tasas que muestra la plataforma (78.6%, 76.0% y 75.0%) usan el encabezado, por eso difieren un poco de las tuyas: explícalo, no lo "corrijas".
- **Puntos del leaderboard = 1 por card vista.** Se verificó en las 435 finalizaciones de set de Cliente H. Sirven para medir interacción (cards por colaborador). No sirven para rankear a quienes terminaron: todos tienen los mismos puntos.
- **Las fechas vienen en UTC.** En Cliente H, la actividad se concentraba entre las 13:00 y las 03:00 UTC. Pásalas a hora local antes de fechar por día o mes y antes de calcular horas pico. Centroamérica (GT, SV, CR) es UTC-6 y República Dominicana UTC-4.
- **País por prefijo telefónico:** 502 Guatemala, 503 El Salvador, 506 Costa Rica, 1809/1829/1849 República Dominicana. Cuenta los teléfonos que no calzan y avisa.
- **Las respuestas correctas no vienen.** Se deducen de los intentos con 100%. Valida la deducción recalculando todos los puntajes; en Cliente H hubo 0 diferencias. Con eso salen el % de acierto por pregunta y la respuesta incorrecta más elegida.
- **Los acentos en la consola de Windows salen como "�".** Escribe la salida del análisis a un .txt en UTF-8 y léelo con Read.

## 3. Métricas y criterios

- **Iniciaron:** al menos un set con fecha en *Started*. **Finalizaron el programa:** todos los sets con fecha en *Completed*. Informa ambos sobre la base del detalle (190), por país y en total.
- **Embudo:** asignados → inició y completó cada set. Calcula la pérdida contra el paso anterior y la acumulada. En Cliente H, la mayor fuga fue no empezar (32 de 190) y luego quedarse dentro del Set 1, el más largo (29 cards, 2 quizzes, mediana de 63 min frente a 24–25 min).
- **Nota final:** el último intento, que es el criterio de la plataforma ("Average score") y del Reporte de Cierre del usuario. **Informa también la nota al primer intento.** La regla de aprobación infla la final: en Cliente H los quizzes de 4 preguntas solo se aprobaban con 4 de 4, todos los que completaron tenían 100%, y el final de 12 pedía 10 de 12. Para deducir la regla, compara el último intento más bajo entre quienes completaron el set con el intento no final más alto.
- **Nota por módulo:** el promedio por persona de los quizzes de ese set; el Set 1 de Cliente H tenía dos. **Promedio general:** el promedio por persona de sus quizzes completados, igual que en el Reporte de Cierre.
- **Diagnóstico frente a evaluación final:** si un quiz del primer set tiene las mismas preguntas que el del último (en Cliente H, el "Quiz" del Set 1 y el del Set 3), compara por persona y por pregunta. Usa solo a quienes tienen ambos (143) y dilo, porque el % por pregunta cambia con la base: 56.7% con todos frente a 55.9% con los 143. Es el dato que más le importa al cliente: en Cliente H fue +8.4 puntos al primer intento, y la pregunta de causa raíz siguió siendo la más débil.
- **Reintentos:** antes de decir "el quiz es difícil", mira cuántas personas los concentran. En Cliente H, 6 personas hicieron 90 de los 102 reintentos del final: es prueba y error, no un quiz mal hecho.
- **Atascados:**
  - El progreso del set dice dónde se detuvieron: 0.13 en el Set 1 de Cliente H era justo después del quiz diagnóstico.
  - Clasifica a cada persona por etapa: set en curso, o terminó un set sin abrir el siguiente.
  - Calcula los días sin actividad al corte.
- **Interacción por país:** cards por colaborador (puntos) e intentos por persona activa.
- **Hábitos:** inicios, finalizaciones e intentos por hora local y por día de la semana. Sirven para recomendar cuándo mandar recordatorios.
- **Ranking por país:**
  - Usa varios indicadores con la posición de cada país: inicio, finalización, nota al primer intento, evaluación final, mejora y cards.
  - "Mejor rendimiento global" es el país que queda entre los dos primeros en los indicadores clave (Costa Rica en Cliente H). No inventes un índice ponderado: el cliente lo discutiría.

## 4. El informe de lanzamiento

**Pregunta al inicio si es mensual o de lanzamiento.** En Cliente H el usuario lo aclaró a mitad de trabajo ("no es un reporte mensual, solo es un informe del lanzamiento") y también mandó la web de referencia después. Saberlo antes evita rehacer secciones.

- **No hay mes anterior.** El comparativo mensual se reemplaza por la **evolución del despliegue**:
  - curva acumulada de inicios y finalizaciones;
  - fecha de arranque de cada país (en Cliente H hubo dos oleadas: GT y SV en agosto, CR y RD desde septiembre);
  - cortes al fin de cada mes;
  - velocidad (% que terminó en menos de 24 h).
- **Estructura del deck de Cliente H (14 diapositivas):**
  1. Portada.
  2. Resumen ejecutivo (4 KPI y 4 viñetas).
  3. El programa: sets, cards, quizzes y las 6S.
  4. Usuarios por país.
  5. Alcance global.
  6. Adopción y finalización por país.
  7. Embudo y cuellos de botella.
  8. Rendimiento académico global.
  9. Rendimiento por país (mapa de calor).
  10. Diagnóstico frente a evaluación final.
  11. Evolución del lanzamiento.
  12. Ranking y reconocimientos.
  13. Tres recomendaciones.
  14. Cierre.
- **El número de recomendaciones lo pone el usuario.** Su prompt pedía 3. El máximo de 2 de S7 es la regla del Excel mensual, no de estos informes.
- **Entregables:**
  - el deck con la marca del cliente (ver `marca/references/casos.md`, caso Cliente H);
  - un **Markdown** con todas las tablas, porque el prompt del usuario lo pedía así;
  - un **anexo en Excel** con la lista nominal de pendientes por prioridad y el cuadro de honor. Es lo que hace accionable la recomendación de reactivar: 6 más avanzados, 10 en curso y 32 sin iniciar.
- **Sin diapositiva de metodología:** el usuario la quitó en Cliente G. Las notas metodológicas van al final del Markdown.

## 5. Flujo con los scripts de Cliente H

Los scripts están en `<proyecto>\Reporte_Cliente H\`, y hay una copia de referencia en `marca\ejemplos\cliente_h\`. Todos leen el mismo JSON, así que las cifras del deck, del Markdown y del anexo coinciden.

1. `python -I analisis_lanzamiento_cliente_h.py <carpeta> _reporte\datos_lanzamiento_cliente_h.json _reporte\metricas_lanzamiento_cliente_h.txt`
   - Lee los exportes y calcula todo.
   - Deja el detalle legible en el .txt. Léelo completo: ahí salen los avisos (cuentas fuera del Overview, umbral de aprobación, cruce con el Reporte de Cierre).
2. `python preparar_recursos.py`: genera el logo, el símbolo y las fotos en `recursos_marca\deck`.
3. `generar_pptx_cliente_h_lanzamiento.py`, `generar_md_cliente_h_lanzamiento.py` y `generar_anexo_cliente_h_lanzamiento.py`.
4. Revisa el deck con `revisar_entrega.py <deck> --png` y míralo diapositiva por diapositiva. Recalcula el anexo con Excel (ver §6).

Para otro cliente de TalentCards, copia el análisis y ajusta:
- `ORDEN_SETS`: los títulos de los sets, en orden;
- `PAISES`: el código, el nombre y el desfase UTC de cada país;
- los quizzes que se comparan como diagnóstico y final (`S1-A` frente a `S3`).

El resto es genérico.

## 6. Tropiezos ya vistos

- **Heredocs en Windows:** un heredoc largo con acentos falló en el Bash ("unexpected EOF"). Escribe los scripts con la herramienta Write.
- **Signo `%` en textos con formato:** un `%` literal dentro de un texto con formato `%` rompe el script ("64% de", "100%:", "% sobre"). Escríbelo `%%`, o arma la frase con f-strings.
- **Recálculo del Excel:** `recalc.py` de la skill xlsx no corre en Windows (`socket.AF_UNIX`). Recalcula con Excel por COM desde PowerShell (`Excel.Application` → `Workbooks.Open` → `CalculateFull()` → `Save()`) y verifica los valores con openpyxl `data_only=True`.
- **Encabezado "#":** se confunde con un error de Excel cuando se buscan celdas que empiezan con "#". Usa "N.º".
