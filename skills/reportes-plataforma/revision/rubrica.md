# Revisión y puntuación de un entregable

Módulo **Review**: control de calidad antes de entregar cualquier presentación, reporte o dashboard. Junta lo que se mide solo (lint) con lo que hay que juzgar mirando (render), y nunca da por hecha una revisión que no se hizo.

## Pasos

1. **Automática.** `python revision/scripts/lint_pptx.py <deck.pptx> --perfil <perfil> --json revision.json`
   Detecta formas fuera del lienzo, texto fuera de márgenes, letra de menos de 7 pt, texto que no cabe, encimados, alineaciones casi iguales, colores fuera de la marca, exceso de texto, texto sospechoso (TODO, None) y gráficas pegadas como imagen. En reportes mensuales, además, `marca/scripts/revisar_entrega.py` (Excel, S7, meses).
2. **Render.** Exporta a PNG (`--png` en los generadores, `reporte.py revisar` en el mensual; PowerPoint en Windows o LibreOffice en macOS y Linux). Mira la hoja de contactos y, a tamaño completo, cada diapositiva con texto propio.
3. **Evaluación subjetiva.** Quien miró el render (Claude, bob o una persona) escribe `evaluacion.json` con una nota de 0 a 10 y el motivo en los criterios que no se miden solos.
4. **Puntuación.** `python revision/scripts/puntuar.py --lint revision.json --evaluacion evaluacion.json --perfil <perfil>`
5. **Corregir e iterar.** Si no llega a 90, corrige en el generador o en los datos (nunca a mano en el PPTX) y vuelve al paso 1. Hasta 3 vueltas; si después de la tercera no llega, entrega con la lista de lo que falta y por qué.

## Rúbrica

| Criterio | Peso | Automático | Subjetivo (mirando el render) |
|---|---:|---|---|
| Exactitud de los datos | 20% | Texto sospechoso; en el mensual, cuadre y errores del Excel | ¿Cada cifra coincide con la fuente? ¿Las variaciones son contra el periodo correcto? |
| Composición visual | 15% | Fuera del lienzo, encimados, márgenes, desbordes | Equilibrio, aire con intención, un punto de entrada |
| Jerarquía visual | 10% | — | Título con la conclusión, tres niveles claros |
| Legibilidad | 10% | Letra mínima, desbordes, encimados | Se lee proyectado y a tamaño de miniatura |
| Consistencia | 10% | Alineación, márgenes, colores | Mismos tamaños, radios y formatos en todo el deck |
| Identidad visual | 10% | Colores fuera de la paleta del perfil | Se reconoce la marca del cliente |
| Accesibilidad | 10% | Letra mínima; contraste del perfil | Identidad nunca solo por color; variaciones con flecha y texto |
| Calidad de redacción | 10% | Exceso de texto; `texto/revisar_textos.py` | Frases cortas, sin relleno, dicen lo que la gráfica no muestra |
| Editabilidad | 5% | Gráficas como imagen | Se puede corregir una cifra sin rehacer la diapositiva |

Cada criterio toma la nota más baja entre lo automático y lo subjetivo. Un criterio sin ninguna de las dos queda **sin evaluar**: el total se informa como parcial y no se puede decir que el entregable cumple 90.

Formato de `evaluacion.json`:

```json
{"evaluador": "bob", "criterios": {
  "exactitud": {"nota": 9, "motivo": "Cifras cuadradas contra el Excel; adopción con el padrón del panel"},
  "jerarquia": {"nota": 8, "motivo": "La diapositiva 4 tiene dos títulos que compiten"},
  "redaccion": {"nota": 9, "motivo": "Paneles de 2 líneas"}}}
```

## Qué no hacer

- No escribas una nota que no salió de mirar el render o de una comprobación.
- No digas "revisado" si no corriste el lint o no viste las imágenes: di qué faltó.
- No "arregles" un dato para que una gráfica se vea mejor.

## Prueba de peor caso

Cada vez que crees o cambies un generador, corre su peor caso (método de break-ui): datos al límite, vacíos, todo en 1, negativos, nulos, idiomas y monedas distintos, paleta de bajo contraste. El de las gráficas es `graficas/demo/peor_caso_graficas.py`; las pruebas automáticas del repositorio repiten esos casos sin render. El diseño se adapta o informa la limitación; nunca cambia los datos en silencio.
