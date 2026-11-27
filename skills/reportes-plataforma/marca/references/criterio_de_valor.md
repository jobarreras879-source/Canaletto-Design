# Cuándo mejorar un reporte y cuándo dejarlo (criterio de valor y créditos)

Los créditos son limitados. Regla de fondo: **si un cambio mejora de verdad una diapositiva o un reporte, se hace; si no aporta valor, no se hace.** "Aporta valor" se decide con criterio, no por costumbre ni por gusto.

## Qué cuenta como valor
Un cambio vale la pena si cumple al menos una:
- corrige un error (texto desbordado, cifra mal etiquetada, elemento fuera del margen);
- quita texto de sobra (ver `texto.md`);
- hace que el cliente entienda el mensaje más rápido;
- agrega algo que el cliente puede usar: una causa, una acción, una advertencia;
- refuerza la identidad de marca dentro de la línea gráfica que el cliente ya tiene.

No cuenta como valor: el gusto sin beneficio para quien lee, rediseñar un deck que ya funciona, unificar el diseño de varios clientes, adornos o fotos que no dicen nada. La línea de marca de cada cliente se conserva; un cambio útil se hace **dentro** de ella.

Para detectar qué se ve mal, bob usa `criterio_visual.md` (guía de dashboards empresariales adaptada a diapositivas). Un incumplimiento de esa guía es un candidato; el cambio solo se hace si pasa la prueba de valor de arriba.

## Quién decide y quién ejecuta

| Agente | Modelo | Para qué | Cuándo llamarlo |
|---|---|---|---|
| **bob** | Opus 5.5, esfuerzo alto | Dice si un cambio candidato vale la pena (CAMBIAR / QUITAR TEXTO / DEJAR) y su costo. No edita. | **En cada reporte**, una vez por cliente, al terminar de generar y antes de max. También cuando hay una mejora candidata o el usuario pide "mejorar" un deck. |
| **lucas** | Sonnet 5.5, esfuerzo alto | Ejecuta lo que bob le indica: edita imágenes (recorte, filtro, fondo, versión oscura) con PhotoCraft si está conectado, o con Python si no. Busca en internet una imagen libre para una diapositiva. | Solo si bob aprobó un cambio que necesita imagen, o el usuario la pidió. |
| **max** | Opus 5.5, esfuerzo extra alto (xhigh) | Revisa que el Excel esté bien y da la visión final del diseño. Veredicto LISTO / LISTO CON AVISOS / NO LISTO. No edita. | Una vez por cliente, al final, con los cambios de bob ya hechos. |

Los tres están definidos en `<proyecto>\.claude\agents\`.

## Flujo de cada reporte

1. **Genera y revisa lo mecánico:** genera, haz el cuadre numérico y `revisar_entrega.py --png`.
2. **Bob, siempre, una vez por cliente** (pedido del usuario, nov/2026). Antes solo se llamaba con un cambio propuesto y en octubre revisó un solo cliente; al correrlo con los 7, ya con max hecho, encontró un error de dato en Cliente E (3 de 6 países) y textos de sobra en Cliente B y Cliente A. Pásale la hoja de contactos de `_reporte\entrega\`, las alertas de `revisar_entrega.py` y, si lo hay, el cambio propuesto. Haz solo lo que marque como CAMBIAR o QUITAR TEXTO, en ese orden de valor (máximo 3 cambios). Si dice NO CAMBIAR NADA, pasa al paso 4.
3. **Un cambio necesita imagen:** llama a **lucas** con el cliente, el tamaño de uso y qué debe mostrar. Colocar la imagen en la diapositiva lo haces tú en el generador.
4. **Al terminar**, con los cambios de bob ya hechos, llama una vez a **max**. Si dice NO LISTO, corrige los bloqueos en el JSON o el generador, regenera y vuelve a llamarlo solo para lo corregido. Si dice LISTO o LISTO CON AVISOS, entrega.

## Cómo llamar a un agente sin gastar de más
- Pasa **rutas y un resumen de 3 a 5 líneas**, no pegues archivos ni conversaciones.
- Un cliente por llamada. No repitas la revisión de los mismos PNG si no cambiaron.
- No llames a max en iteraciones intermedias: es el control más caro y va al final.
- Si el usuario pide expresamente saltarse un agente, respétalo y dilo en la entrega.
