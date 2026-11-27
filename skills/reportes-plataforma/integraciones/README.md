# Integraciones y contrato de datos

Módulos **Data** e **Integrations**. Cada integración lee una fuente (TalentLMS, CSV, Excel...) y entrega un **dataset normalizado** (`schemas/datos.schema.json`). Los dashboards y las presentaciones solo conocen ese contrato, así que no dependen del origen.

```
fuente ──► integración ──► dataset normalizado ──► validar_datos.py ──► dashboard / presentación / gráfica
```

## Contrato

| Parte | Qué lleva |
|---|---|
| `fuente` | `tipo` (talentlms, talentcards, csv, excel, google_sheets, sql, api, manual, demo), descripción, fecha y `ficticio` en demos |
| `periodo` | Etiqueta del periodo ("Octubre 2026") y del anterior, si existe |
| `formato` | `locale` (separadores de miles y decimales) y `moneda` |
| `kpis` | `id`, `nombre`, `valor`, `anterior`, `meta`, `unidad`, `formato` (num, pct, moneda, horas, decimal), `subir_es_bueno`, `tendencia` |
| `series` | `id`, `nombre`, `tipo` (temporal, categorica, composicion, distribucion, relacion, etapas, plan), `objetivo` opcional y `puntos` (`x`, `y`, `y2`, `z`, `grupo`) |
| `tablas` | Tablas de apoyo (anexos) |

Reglas del contrato:
- **Un valor que falta es `null`, nunca 0.** Las gráficas lo marcan "s/d" o cortan la línea.
- **Sin datos personales:** nombres, correos y teléfonos no entran (el validador lo revisa).
- Los porcentajes van de 0 a 1.
- Los datasets con datos de clientes se guardan en la carpeta del cliente, nunca en el repositorio.

Validar: `python datos/scripts/validar_datos.py <dataset.json>` (esquema, nulos, negativos en conteos, porcentajes fuera de rango, x repetidas, KPI sin anterior y datos personales). Nunca corrige: informa.

## Integraciones disponibles

| Integración | Estado | Uso |
|---|---|---|
| TalentLMS (exportes) | Implementada | El motor calcula (`motor/scripts/reporte.py datos`); `integraciones/talentlms/talentlms_a_datos.py` traduce su `datos_AAAA_MM.json` al contrato, sin datos personales |
| TalentCards (exportes) | Parcial | Procedimiento manual en `motor/references/talentcards.md`; sin adaptador al contrato todavía |
| CSV (y Excel o Google Sheets guardados como CSV) | Implementada | `integraciones/csv/csv_a_datos.py --kpis kpis.csv --series series.csv --periodo ... --locale es-ES` |
| Excel directo (.xlsx) | Planificada | Mientras, guarda como CSV UTF-8 |
| Google Sheets (API) | Planificada | Mientras, descarga como CSV |
| SQL, CRM, ERP, API REST, Moodle y otros LMS | Planificadas | Ver "Agregar una integración" |

Formato de los CSV: ver el docstring de `csv_a_datos.py` y los ejemplos de `datos/ejemplos/*.csv` (todos ficticios). Una celda vacía es `null`; un número que no se entiende detiene la conversión con fila y columna.

## Agregar una integración

1. Crea `integraciones/<fuente>/<fuente>_a_datos.py` con una función `convertir(...) -> dict` que devuelva el dataset y un `main()` con `--salida`.
2. Lee la fuente sin modificarla. Credenciales solo por variables de entorno (ver `.env.example` en el repositorio), nunca en el código ni en el dataset.
3. No copies datos personales. Agrega lo que haga falta (conteos por curso, por área) antes de escribir el dataset.
4. Valida con `validar_datos.revisar(ds)` antes de guardar y muestra los avisos.
5. Agrega un ejemplo ficticio y una prueba en `tests/` del repositorio.
6. Anótala en la tabla de arriba con su estado real.
