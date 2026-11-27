# Clientes y temas

Estado de cada cliente en el motor, dónde está su generador vigente y qué cuidar. Léelo en el paso 1 de cada reporte, junto con el `motor/clientes/<id>.json` del cliente (campo `publico` y, si existe, `tema_pendiente`). Los clientes reales de la instalación original no se suben al repositorio: agrega aquí los tuyos.

| Estado | Clientes |
|---|---|
| **Tema propio listo** (diseño idéntico a sus reportes) | |
| **Tema pendiente**: `generar` se niega, salvo con `--borrador` | |
| **Sin línea de marca** (cliente nuevo) | Diseño genérico (`motor/scripts/rm/deck.py`) con los colores de su JSON |
| **Fuera del motor** (TalentCards) | Ver `motor/references/talentcards.md` |

## Clientes con tema pendiente

| Cliente | Scripts del último mes entregado | Método / cuidado |
|---|---|---|
| | | |

Mientras un cliente tenga el tema pendiente, su reporte se hace con esos scripts. Puedes usar `datos` igual para validar cifras.

## Público y enfoque de cada cliente

Cada plataforma tiene un público y un propósito distintos (empleados, estudiantes o ambos), y por eso le interesan temas distintos. **Las definiciones de las métricas son comunes** (finalizaciones por fecha, horas con días, C4 desde Visión general) salvo excepciones documentadas, para que los meses sigan siendo comparables. El público va en el campo `publico` del JSON del cliente; pregúntalo al darlo de alta.

**El tema vigente es el del último mes entregado.** Se cambia solo si el cambio aporta valor (ver `marca/references/criterio_de_valor.md`) o el usuario lo pide.

## Portar un tema (para cerrar un pendiente)

1. Copia el último generador del cliente a `motor/temas/<id>.py`.
2. Cambia las constantes de ruta y mes por `CTX` (`xlsx`, `out`, `mes`, `mes_ant`, `anio`, `licencia`, `datos`, `hallazgos`, `cfg`, `recursos`).
3. Toma las cifras de `CTX['datos']` y los textos escritos a mano de `CTX['hallazgos']['textos']`, con un texto calculado de respaldo.
4. Deja un docstring con las claves de texto que usa y termina con `N_GENERADAS = len(prs.slides._sldIdLst)`.
5. Si tiene hojas propias en el Excel, agrégalas en el mismo tema, antes del deck.
6. Genera con `--salida` a una carpeta temporal y compara contra el deck real del mes anterior.
7. Si todo cuadra, quita `tema_pendiente` del JSON.

## Cliente nuevo

1. Copia `motor/clientes/_plantilla_cliente.json.ejemplo` a `motor/clientes/<id>.json`.
2. Llena el dominio (hoja "Visión general" → Dominio), la licencia, los dos colores de marca (primario oscuro y acento) y el `publico`.
3. Si todavía no tiene línea de marca, se usa el diseño genérico. Revisa `motor/references/diseno.md` y, para sus gráficas, `graficas/catalogo.md`.
