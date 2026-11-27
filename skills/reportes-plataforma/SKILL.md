---
name: reportes-plataforma
description: Reportes de plataforma de TalentLMS y TalentCards en una sola skill. Calcula las cifras y llena el Excel _LLENO, arma el PowerPoint con la línea de marca de cada cliente, diseña o rediseña decks con la web, el logo o el tema de TalentLMS del cliente, dibuja gráficas nativas y editables y revisa diseño y texto antes de enviar (impeccable, apple-design, break-ui, taste-design y humanizar-texto). Úsala siempre que el usuario pida el reporte de un mes, llenar la plantilla, el PPT o deck mensual, procesar exportes, hallazgos y recomendaciones, comparar contra el mes anterior, dar de alta un cliente, un informe de lanzamiento, por país o de crecimiento, mejorar o rediseñar un deck, sacar recursos de una web, elegir o hacer una gráfica, o revisar un reporte antes de mandarlo, aunque no diga skill.
---

# Reportes de plataforma

Una sola skill para todo el trabajo de reportes de los clientes de TalentLMS y TalentCards: el motor que calcula las cifras y llena el Excel, el diseño de cada deck con la marca del cliente, las gráficas, la revisión de diseño y la de texto. Reemplaza a las antiguas `reporte-mensual` y `presentaciones-de-marca`, e incluye copias de `impeccable`, `apple-design`, `break-ui`, el resto de las guías de emilkowalski, `stitch-skills` (con `taste-design`) y `humanizar-texto`.

Tu trabajo como Claude es lo que no se puede automatizar: leer los datos, decidir qué le importa al cliente este mes, escribirlo en `hallazgos_<mes>.json` y revisar con la vista el resultado.

| Carpeta | Qué tiene | Cuándo leerla |
|---|---|---|
| `motor/` | `scripts/reporte.py` (datos, generar, revisar), clientes, temas por cliente, plantilla de Excel y reglas de métricas | En todo reporte mensual |
| `marca/` | Cosechar recursos de una web, sistema visual, kit de piezas `pptx_kit.py`, revisión de entrega, casos y ejemplos | Al diseñar o rediseñar un deck y antes de entregar |
| `graficas/` | Kit de gráficas nativas `graficas.py`, `catalogo.md`, galería, carrusel de 152 diseños con los votos del usuario y referencias visuales | Antes de poner o cambiar una gráfica |
| `diseno/` | `aplicar_en_decks.md` (qué aplicar de cada guía en un PPTX) y las guías copiadas: `impeccable/`, `emilkowalski/`, `stitch-skills/` | En la revisión de cada reporte |
| `texto/` | `humanizar-texto/guia.md` y `revisar_textos.py` | Al escribir hallazgos, paneles y títulos |
| `agentes/` (solo en el repositorio) | Copias de bob, lucas y max para `.claude/agents/` | Al instalar la skill en otro equipo |

Todos los comandos se corren desde la carpeta de la skill (en este equipo, `<skill>`):

```bash
cd "<skill>"
python motor/scripts/reporte.py clientes            # lista clientes y si tienen tema propio
```

Las carpetas de los clientes se buscan en la raíz del proyecto (la que contiene a `.claude`). Si la skill está instalada global, la raíz es la carpeta desde donde corres el comando, o la que digas en la variable `REPORTE_RAIZ`.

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

## Diseñar o rediseñar un deck con la marca del cliente

Cuando el usuario pide mejorar o cambiar el diseño ("lo veo feo", "rediséñalo"), seguir la línea de una web, usar los colores o el logo de su TalentLMS, o un informe de lanzamiento o de crecimiento con su marca. Los mejores decks de sept/2026 fueron Cliente C, Cliente I y Cliente E; cada caso, con colores, archivos y lecciones, está en `marca/references/casos.md` y sus generadores en `marca/ejemplos/`. El usuario pidió "dedicarle mucho diseño y empeño".

1. **Pedir la marca (una vez por cliente).** No inventes colores. Pide la web del cliente o de su programa; la captura de *Temas* de su TalentLMS (Primario, Barra superior, Barra lateral, Botones, Fondo y fuente); el logo (portal `<dominio>.talentlms.com`, la web o el usuario); permiso para tomar recursos de la web; y el tipo de informe. Si el tema y la web no coinciden, mandan los colores del tema.
2. **Cosechar recursos:**
   ```bash
   python marca/scripts/cosechar_web.py https://cliente.com/ --destino "<proyecto>\<Cliente>\recursos_marca"
   ```
   Baja las imágenes (también las de los CSS), pasa los SVG a PNG, captura la portada, cuenta colores y fuentes y arma `hoja_imagenes.png`. Revísala con la vista: los dibujos de marca suelen ser SVG; fotos de personas y logos de terceros casi nunca sirven; si la captura dice "you have been blocked", usa las imágenes que sí bajaron. Arregla imágenes con `marca/scripts/preparar_marca.py` (`recortar`, `circulo`, `svg_color`, `textura`, `colores`, `transparente`, `oscuro --conservar <hex>`) y deja un `preparar_recursos.py` en la carpeta del cliente para repetirlo cada mes. Las capturas de producto para tips salen de talentlms.com con `--sin-rastreo`, citando "Imagen: talentlms.com".
3. **Sistema visual:** lee `marca/references/sistema_visual.md` antes de escribir código. De 3 a 5 tokens de color con nombre de la marca; solo fuentes de Windows y Office (tabla de equivalencias en ese archivo); un elemento distintivo de la web en todas las diapositivas; tracking de `apple-design` §15 en cifras y títulos de 20 pt o más; logo en pastilla blanca si un color no se lee sobre el fondo; rejilla de 10 × 5.625 in con márgenes de 0.45 a 9.55 y pie en y = 5.27–5.45.
4. **Construir:** cliente con tema en el motor → el diseño va en `motor/temas/<id>.py` y aplica a todos los meses (respalda el anterior en `<Cliente>\<Mes>\_reporte\<id>_tema_anterior.py`); tema pendiente → generador en la carpeta del mes; fuera del motor (Cliente H) → generador en la carpeta del cliente. Piezas reutilizables en `marca/scripts/pptx_kit.py` (formas, texto con estilos, píldoras, foto recortada, captura enmarcada, tarjetas KPI, degradado, paralelogramo, filete, polilínea, foto en diagonal, marca de agua). Gráficas con `graficas/scripts/graficas.py` (siguiente sección). Textos según `marca/references/texto.md`: como máximo 3 diapositivas con panel de lectura, de 2 líneas.
5. **Revisar y entregar:** igual que el paso 4 del mensual, más el peor caso de `break-ui` cuando creas o cambias un generador (al límite, vacío y todo en 1; detalle en `diseno/aplicar_en_decks.md`).

**Reporte de crecimiento** (solo si el usuario lo pide; con Cliente E fue de una vez): `python marca/scripts/patrones_uso.py --informe "<Reporte General.xlsx>" --timelines <líneas de tiempo...> --salida datos_patrones.json`. Muestra primero los datos y las ideas en el chat, el usuario elige y luego se arma el deck. Catálogo de ideas en `marca/references/reporte_crecimiento.md`.

**Informe de lanzamiento** (formato Cliente H): sin mes anterior. Cifras de `motor/references/talentcards.md` (o del motor si es TalentLMS); deck de 14 diapositivas (portada, resumen, programa, usuarios por país, alcance, adopción por país, embudo, notas globales y por país, diagnóstico frente a final, oleadas, ranking, 3 recomendaciones y cierre); entrega de deck, Markdown y anexo en Excel. Detalle en `marca/references/casos.md`.

## Gráficas

Lee `graficas/catalogo.md` antes de poner o cambiar una gráfica: qué gráfica va con cada dato, cómo se llama la función, paletas validadas y reglas (un solo eje, color por su función, texto en tinta, marcas finas, nada fuera de su caja).

- Kit: `graficas/scripts/graficas.py` (formas nativas y editables de PowerPoint, con la paleta del cliente).
- Carrusel: `graficas/carrusel/catalogo_graficas.html`, 152 diseños. El usuario votó en nov/2026: 142 le gustan y 10 no (lista en `graficas/carrusel/votos.json` y en `catalogo.md` §5). Propón solo diseños aprobados; para usar uno que todavía no está en el kit, porta su función del carrusel a `graficas.py`.
- Antes de entregar, valida los colores de serie con el validador de la skill `dataviz`.
- Cada cambio en `graficas.py` se prueba con `graficas/demo/demo_graficas.py --png` y `graficas/demo/peor_caso_graficas.py`.

## Clientes y temas

| Estado | Clientes |
|---|---|
| Tema propio listo | Cliente A, Cliente B (Cliente I solo como referencia visual: ya no se le genera reporte) |
| Tema pendiente (`generar` se niega salvo con `--borrador`) | Cliente C, Cliente D, Cliente E, Cliente F, Cliente G |
| Sin línea de marca (cliente nuevo) | Diseño genérico (`motor/scripts/rm/deck.py`) con los colores de su JSON |
| Fuera del motor (TalentCards) | Cliente H |

El detalle de cada uno (scripts vigentes, método de cálculo, qué cuidar), cómo portar un tema y cómo dar de alta un cliente están en `motor/references/clientes.md`. **El tema vigente es el del último mes entregado** y se cambia solo si aporta valor (lo decide bob) o el usuario lo pide.

## Qué no hacer

- No cuentes filas de la hoja "Usuarios" como registrados (es el padrón histórico con bajas) ni copies números del reporte anterior: el motor recalcula el mes anterior.
- No escribas "Mejoró/Bajó" sin dato real del mes anterior, ni metas un tercer hallazgo "en letra chica".
- No cambies el diseño de un cliente por gusto ni unifiques los temas de dos clientes: cada uno conserva su línea de marca. Una mejora que aprueba bob se hace en su tema y aplica a los meses siguientes.
- No uses colores del brief o de la web si el usuario dio los de su TalentLMS, ni fuentes que no vengan con Office, ni un logo de baja resolución o una foto borrosa estirada (busca una del tema en buena resolución, de un banco libre y con crédito).
- No publiques un informe como página web ni lo subas a un servicio externo por tu cuenta: lleva la marca de un tercero, datos internos y, en los anexos, nombres y teléfonos. Entrégalo como archivos.
- No digas que una función de TalentLMS está en el plan del cliente sin verificarlo.
- No saques datos de otra plataforma hasta que el usuario diga cuál.
- No corras el lanzador, el detector ni el modo live de `impeccable` para un PPTX (ver `diseno/aplicar_en_decks.md`).

## Referencias

- `motor/references/reglas.md`: definición de cada métrica, reglas de S7 y casos especiales (dominio equivocado, cohortes, formato de 12 h, informe partido, días en horas).
- `motor/references/clientes.md`: estado, scripts y cuidados de cada cliente; portar un tema; cliente nuevo.
- `motor/references/talentcards.md`: exportes de TalentCards y formato del informe de lanzamiento.
- `motor/references/diseno.md` y `filosofia_visual.md`: diseño del deck genérico y de su portada.
- `marca/references/`: `casos.md`, `sistema_visual.md`, `criterio_visual.md`, `texto.md`, `criterio_de_valor.md` (agentes), `revision_entrega.md`, `reporte_crecimiento.md`.
- `diseno/aplicar_en_decks.md` (qué aplicar de cada guía) y `diseno/FUENTES.md` (origen y licencias de las copias).
- `graficas/catalogo.md` y `graficas/referencias/LEEME.md`.
- `texto/humanizar-texto/guia.md`.
- Skills que complementan si están instaladas (el flujo sigue sin ellas): `pptx` (validación), `dataviz` (reglas y validador de paletas), `xlsx` (trabajo extra en el Excel) y `design:design-critique` (no reemplaza a bob).
