# Reporte mensual de plataforma (TalentLMS y TalentCards)

Flujo completo del reporte mensual de un cliente: datos, hallazgos, generación, revisión y entrega. Es el módulo **Reports** con la integración de **TalentLMS** (el motor lee sus exportes). Para un reporte o deck con datos de otro origen usa `presentaciones/` con un dataset normalizado (`integraciones/README.md`).

Todos los comandos se corren desde la carpeta de la skill. Las carpetas de los clientes se buscan en la raíz del proyecto (la que contiene a `.claude`); con la skill instalada global, la raíz es la carpeta desde donde corres el comando o la de `REPORTE_RAIZ`.

## Arranque rápido (reporte mensual de un cliente con tema listo)

1. `python motor/scripts/reporte.py datos <cliente> <mes>` y leer todas las ALERTAS.
2. Escribir `hallazgos_<mes>.json` (máximo 2 ítems, textos cortos).
3. `python motor/scripts/reporte.py generar <cliente> <mes>`.
4. Cuadrar cifras, `python motor/scripts/reporte.py revisar <cliente> <mes>`, `marca/scripts/revisar_entrega.py`, bob y max.
5. Entregar.

Si el cliente tiene el tema pendiente o está fuera del motor, mira `motor/references/clientes.md` antes de empezar.

## Antes de empezar: qué informe es y de qué plataforma

Confirma dos cosas antes de calcular. Si cambian a mitad de camino, se rehacen secciones enteras: con Cliente H, el usuario aclaró a mitad de trabajo que no era mensual y mandó después la web de referencia.

- **Tipo de informe.** El *mensual* compara contra el mes anterior y sigue la plantilla y la regla de S7. Uno *de lanzamiento o de cierre* no tiene mes anterior: el comparativo se cambia por la evolución del despliegue y el número de recomendaciones lo fija el usuario. El *de crecimiento* solo se hace si el usuario lo pide.
- **Plataforma.** Los exportes de TalentLMS van por el motor. Los de TalentCards (`live_aws_tcards_*.xlsx`, uno por set) el motor no los lee: sigue `motor/references/talentcards.md`.
- **Público del cliente.** Está en el campo `publico` de `motor/clientes/<id>.json` (empleados, estudiantes o ambos). Léelo antes de redactar: cambia qué métrica pesa y qué recomendación sirve.

## Reporte mensual (en este orden)

### 1. Datos
```bash
python motor/scripts/reporte.py datos <cliente> <mes>      # ej: datos cliente_a septiembre
```
- Reconoce los archivos por contenido: informe general (también en varias partes), línea de tiempo y reporte personalizado. Toma la línea de tiempo del mes anterior de la carpeta hermana.
- Imprime la tabla mes anterior / mes actual, las fuentes y las **ALERTAS**. Léelas todas: dominio equivocado, recambio de cohorte, C4 manual, sesiones de más de 8 h, finalizaciones marcadas por un admin, etc.
- **Finalizaciones marcadas por un admin** ("El progreso del usuario X en el curso Y ha sido completado por Super Admin"): el motor las saca de los dos meses y lo avisa. TalentLMS les deja una fecha vieja y inflan el mes anterior (Cliente A oct/2026: 643 caducadas subían septiembre de 318 a 932). No las presentes como hallazgo sin preguntarle al usuario quién las marcó.
- **Línea de tiempo exportada antes del cierre:** la hoja "Línea de tiempo" del informe general trae los últimos 1,000 eventos y puede tapar el hueco; compárala antes con el CSV. Ejemplo en `Cliente B\octubre\_reporte\complemento_linea_de_tiempo.py`.
- El detalle queda en `<carpeta del mes>\_reporte\datos_AAAA_MM.json`. Consúltalo con `grep` o un script corto; no lo cargues entero.
- Si falta la carpeta del mes o un exporte, dile al usuario la ruta exacta y qué exportar. No inventes cifras.
- **Usuarios registrados:** salen de "Visión general". Si el usuario da el número de su panel, ese manda: pásalo con `--registrados N` en `datos` y `generar` y corrige el JSON de hallazgos. Si no lo dio, pregúntalo antes de entregar.

### 2. Análisis → `hallazgos_<mes>.json`
Escríbelo en la carpeta del mes. Antes, lee `motor/references/reglas.md` §3: **S7 admite máximo 2 ítems**, contando hallazgos y recomendaciones juntos. La composición la dictan los datos; un ítem bueno vale más que dos de relleno.

**Dónde buscar** en `datos_AAAA_MM.json`: un curso con más del 20% de las finalizaciones; notas con pocos valores distintos (80 o 100), señal de un examen que no mide; recambio de cohorte o adopción mayor a 100%; cursos con inscritos sin inicios; caída o subida fuerte de inicios de sesión; una sesión de más de 8 h o cuentas internas que distorsionan; una campaña o curso obligatorio que cerró.

**Para elegir los 2 ítems:** 1) mayor impacto, 2) acción concreta para el próximo mes, 3) el cliente no lo sabe ya.
- No recomiendes "enviar un recordatorio a quienes no han empezado": el usuario no le ve valor. Si no hay otra acción concreta, deja solo el hallazgo.
- No pongas en el deck notas ni asteriscos sobre finalizaciones de más de 8 h: esa alerta es solo para ti.

```json
{
  "filas": [
    {
      "titulo": "El examen del curso de sismo solo da dos notas",
      "hallazgo": "El curso \"¿Qué hacer en caso de un sismo? 2026\" concentró 202 de las 706 finalizaciones (29%), pero sus notas caen en solo dos valores: 80 o 100.",
      "recomendacion": "Revisar el examen antes de la próxima campaña masiva: que casi la mitad pierda exactamente los mismos puntos apunta a una pregunta mal formulada.",
      "prioridad": "Alta",
      "estado": "Abierto",
      "cifras": [["202", "finalizaciones del curso"], ["29%", "del total del mes"]],
      "titulo_recomendacion": "Revisar el examen antes de la próxima campaña",
      "cifras_recomendacion": [["80 / 100", "únicas notas"]]
    }
  ],
  "textos": {
    "actividad": "Párrafo de lectura para la diapositiva de actividad",
    "comparativo": "Por qué subió o bajó frente al mes anterior"
  }
}
```

- `filas` va a S7 del Excel y a la diapositiva de hallazgos. Deja `""` en el lado que no aplique. `titulo`, `cifras`, `titulo_recomendacion` y `cifras_recomendacion` los usan los temas con tarjetas (Cliente B, genérico).
- `textos` es opcional; las claves de cada tema están en el docstring de `motor/temas/<cliente>.py` (Cliente I: actividad, progreso, horas, comparativo, notas; Cliente B: actividad, rutas, areas; Cliente A: ninguna).
- **Escribe poco.** Cada texto, 2 líneas (unas 30 palabras), con algo que la diapositiva no muestra: una causa, una decisión o una advertencia. No repitas cifras de las tarjetas ni expliques cómo se calculó. Si no hay nada de eso, omite la clave. Reglas completas en `marca/references/texto.md`.
- Si no sabes la causa, describe el dato sin inventarla o pregúntale al usuario.
- **Convenciones:** español; mes en minúscula dentro de la frase y con mayúscula en títulos; miles con coma ("1,224"); horas como "167 h"; tono directo, sin "cabe destacar" ni "se observa que".
- Pasa el JSON por `python texto/revisar_textos.py "<hallazgos_<mes>.json>"` (reglas de `texto/humanizar-texto/guia.md`) y lee lo que marque.

### 3. Generar
```bash
python motor/scripts/reporte.py generar <cliente> <mes>
```
- Llena la plantilla limpia (la de la carpeta o `motor/assets/plantilla`), corre el tema del cliente (hojas propias, como S8 a S11 de Cliente B, y el deck) y valida el PPTX con la skill `pptx` si está instalada.
- Si el archivo ya existe, se detiene: `--sobrescribir` solo si el usuario lo pide o lo generaste tú en esta sesión. `--borrador` genera sin hallazgos (sufijo `_BORRADOR`). `--salida DIR` escribe en otra carpeta para pruebas.
- `PermissionError`: el Excel o el PPT están abiertos; pide que los cierren.

### 4. Revisar (obligatorio antes de entregar)
**Cuadre numérico primero:** completados + en progreso + no iniciados = total de inscripciones; las cifras del deck coinciden con las del Excel (registrados, activos, nuevos, completados y horas); el mes anterior es el recalculado por el motor, no el copiado del reporte viejo.

```bash
python motor/scripts/reporte.py revisar <cliente> <mes>
python marca/scripts/revisar_entrega.py "<deck.pptx>" --mes Octubre --excel "<..._LLENO.xlsx>" --png
```
- `revisar` exporta cada diapositiva a PNG con PowerPoint y arma `_reporte\revision\hoja_de_contactos.png`. Mira la hoja y, a tamaño completo, cada diapositiva con texto propio. Texto que se sale o se encima: **acorta el texto en el JSON** y regenera; nunca edites el PPTX a mano.
- `revisar_entrega.py` encuentra lo mecánico (formas fuera, "None", "BORRADOR", meses de otro periodo, errores del Excel, S7 con más de 2 filas). Sigue `marca/references/revision_entrega.md`: sin ese paso un reporte no está "listo para enviar".
- **Diseño, en cada reporte:** sigue `diseno/aplicar_en_decks.md`. Dice qué leer de `impeccable` (craft-floor y polish), de `apple-design` (§15 y §16), de `break-ui` (el peor caso) y de `taste-design` (vetos), qué revisar en el deck, qué no aplica a un PPTX y qué manda cuando chocan con la marca del cliente.
- **Agentes** (`marca/references/criterio_de_valor.md`): una vez por cliente y antes de max, llama a **bob** (Opus 5.5, alto) con la hoja de contactos y las alertas de `revisar_entrega.py`, y haz solo lo que apruebe. Si el cambio necesita editar o buscar una imagen, llama a **lucas** (Sonnet 5.5, alto), que solo ejecuta lo que bob indica. Al final, una vez por cliente, **max** (Opus 5.5, extra alto) revisa el Excel y da la visión final. Los créditos son limitados: no llames a lucas sin un cambio aprobado ni a max antes de terminar.

### 5. Entregar
Dile al usuario, en pocas líneas: dónde quedaron el Excel y el PPT; las cifras principales y su variación; qué alertas siguen vigentes y qué queda manual (C4 si no hubo informe general); cualquier supuesto que tomaste.

## Clientes y temas

| Estado | Clientes |
|---|---|
| Tema propio listo | Cliente A, Cliente B (Cliente I solo como referencia visual: ya no se le genera reporte) |
| Tema pendiente (`generar` se niega salvo con `--borrador`) | Cliente C, Cliente D, Cliente E, Cliente F, Cliente G |
| Sin línea de marca (cliente nuevo) | Diseño genérico (`motor/scripts/rm/deck.py`) con los colores de su JSON |
| Fuera del motor (TalentCards) | Cliente H |

El detalle de cada uno (scripts vigentes, método de cálculo, qué cuidar), cómo portar un tema y cómo dar de alta un cliente están en `motor/references/clientes.md`. **El tema vigente es el del último mes entregado** y se cambia solo si aporta valor (lo decide bob) o el usuario lo pide.

## Qué no hacer en un reporte mensual

- No cuentes filas de la hoja "Usuarios" como registrados (es el padrón histórico con bajas) ni copies números del reporte anterior: el motor recalcula el mes anterior.
- No escribas "Mejoró/Bajó" sin dato real del mes anterior, ni metas un tercer hallazgo "en letra chica".
- No cambies el diseño de un cliente por gusto ni unifiques los temas de dos clientes: cada uno conserva su línea de marca. Una mejora que aprueba bob se hace en su tema y aplica a los meses siguientes.
- No uses colores del brief o de la web si el usuario dio los de su TalentLMS, ni fuentes que no vengan con Office, ni un logo de baja resolución o una foto borrosa estirada (busca una del tema en buena resolución, de un banco libre y con crédito).
- No publiques un informe como página web ni lo subas a un servicio externo por tu cuenta: lleva la marca de un tercero, datos internos y, en los anexos, nombres y teléfonos. Entrégalo como archivos.
- No digas que una función de TalentLMS está en el plan del cliente sin verificarlo.
- No saques datos de otra plataforma hasta que el usuario diga cuál.
- No corras el lanzador, el detector ni el modo live de `impeccable` para un PPTX (ver `diseno/aplicar_en_decks.md`).
