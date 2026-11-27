---
name: reportes-plataforma
description: Canaletto Design. Diseña dashboards, presentaciones, reportes empresariales y gráficas nativas y editables de PowerPoint con la marca de cada cliente, con datos de TalentLMS, TalentCards, CSV o Excel. Úsala cuando pidan un dashboard o tablero de indicadores, un deck o presentación con datos (ejecutiva, comercial, financiera, de capacitación o de proyecto), el reporte mensual de un cliente de plataforma (llenar la plantilla, el PPT, hallazgos, comparar contra el mes anterior, dar de alta un cliente), elegir o dibujar una gráfica, aplicar o crear la identidad visual de una marca en un entregable, rediseñar un deck con la web del cliente o revisar un entregable antes de enviarlo, aunque no digan "skill". No es para diseñar interfaces web o apps (para eso, impeccable) ni para análisis de datos sin entregable visual.
license: MIT. Las guías de terceros en diseno/ conservan su licencia (Apache-2.0 y MIT).
compatibility: Claude Code u otro agente compatible con Agent Skills. Python 3.10 o más con python-pptx, openpyxl, lxml, Pillow y jsonschema. El render a PNG usa PowerPoint en Windows o LibreOffice en macOS y Linux.
metadata:
  version: "1.1.0"
  proyecto: "Canaletto Design"
---

# Canaletto Design

Skill para entregables de datos con diseño: dashboards, presentaciones, reportes y gráficas en PowerPoint, con formas nativas y editables y la marca de cada cliente. Nació para los reportes mensuales de TalentLMS y TalentCards; hoy trabaja con cualquier origen a través de un contrato de datos común.

Tu trabajo como Claude es lo que no se automatiza: entender qué decisión tiene que tomar quien lee, elegir qué mostrar, escribir títulos que digan la conclusión y revisar a la vista el resultado.

## Qué leer según la tarea

Carga solo el módulo de la tarea. Para dashboards, presentaciones y rediseños, lee además una vez `nucleo/sistema_diseno.md` (reglas comunes de diseño). Una gráfica suelta ya trae sus reglas en `graficas/catalogo.md`, y el reporte mensual con tema listo las trae en `diseno/aplicar_en_decks.md`: ahí no hace falta.

| Tarea | Lee | Ejecuta |
|---|---|---|
| Reporte mensual de un cliente de TalentLMS o TalentCards | `motor/flujo_mensual.md` (y lo que ahí indique) | `motor/scripts/reporte.py datos / generar / revisar` |
| Dashboard o tablero de indicadores | `dashboards/guia.md` | `dashboards/scripts/dashboard.py <spec.json> --png` |
| Presentación o reporte con datos de otro origen | `presentaciones/composiciones.md`, `integraciones/README.md` | `presentaciones/scripts/presentacion.py <spec.json> --png` |
| Elegir, dibujar o cambiar una gráfica | `graficas/catalogo.md` | `graficas/scripts/selector.py`, kit `graficas/scripts/graficas.py` |
| Diseñar o rediseñar un deck con la marca (web, logo, tema de TalentLMS) | `marca/flujo_diseno.md`, `marca/references/sistema_visual.md` | `marca/scripts/cosechar_web.py`, `pptx_kit.py` |
| Crear o revisar un perfil de marca (tokens) | `schemas/marca.schema.json`, ejemplos en `nucleo/tokens/` | `nucleo/scripts/marca.py validar <perfil>` |
| Convertir datos de CSV, Excel u otra fuente | `integraciones/README.md` | `integraciones/csv/csv_a_datos.py`, `datos/scripts/validar_datos.py` |
| Revisar un entregable antes de enviarlo | `revision/rubrica.md`; en PPTX, `diseno/aplicar_en_decks.md` | `revision/scripts/lint_pptx.py`, `revision/scripts/puntuar.py` |
| Escribir títulos, lecturas o hallazgos | `texto/humanizar-texto/guia.md` | `texto/revisar_textos.py` |
| Decidir qué agente llamar | `nucleo/agentes.md` | bob, lucas, max |

Los comandos se corren desde la carpeta de la skill. Las guías completas de terceros (`diseno/impeccable`, `diseno/emilkowalski`, `diseno/stitch-skills`) se leen solo cuando un archivo de arriba lo indica.

## Reglas que valen siempre

- **No inventes datos.** Un valor que falta se marca "s/d"; si falta un exporte o una cifra, di la ruta exacta y qué exportar. El kit no rellena ni corrige datos: avisa.
- **La marca del cliente manda.** Cada cliente conserva su línea; no unifiques diseños ni cambies uno por gusto. Una mejora pasa por el criterio de bob (`marca/references/criterio_de_valor.md`).
- **Nativo y editable.** Gráficas como formas de PowerPoint y solo fuentes de Windows y Office. Una imagen solo cuando no hay alternativa.
- **Privacidad.** No publiques informes como página web ni subas datos de clientes a servicios externos. Los perfiles de marca reales van en `<proyecto>/marcas/` y los datos en la carpeta del cliente, nunca en el repositorio.
- **No saques datos de otra plataforma** hasta que el usuario diga cuál.
- **Revisa antes de entregar:** revisión automática, render a PNG y rúbrica. No digas que algo está revisado o que cumple 90 si no lo comprobaste.
- **No corras el lanzador, el detector ni el modo live de impeccable** para un PPTX.
- **Poco texto:** cada texto dice lo que la diapositiva no muestra (una causa, una decisión, una advertencia).

## Comandos frecuentes

```bash
python motor/scripts/reporte.py clientes                          # clientes y si tienen tema propio
python motor/scripts/reporte.py datos <cliente> <mes>             # cifras y ALERTAS del mes
python graficas/scripts/selector.py comparacion --categorias 8    # qué gráfica usar
python dashboards/scripts/dashboard.py dashboards/ejemplos/aurora_comercial.json --png
python presentaciones/scripts/presentacion.py presentaciones/ejemplos/aurora_ejecutiva.json --png
python revision/scripts/lint_pptx.py <deck.pptx> --perfil <perfil> --json revision.json
python revision/scripts/puntuar.py --lint revision.json --evaluacion evaluacion.json
```

## Estructura

| Carpeta | Módulo | Qué tiene |
|---|---|---|
| `nucleo/` | Core | Sistema de diseño, perfiles de marca (tokens), piezas compartidas de composición, agentes |
| `graficas/` | Charts | Kit de 29 gráficas, catálogo de 152 diseños con metadatos y votos, selector, galería y peor caso |
| `dashboards/` | Dashboards | Generador de dashboards estáticos y guía de KPI por audiencia y dominio |
| `presentaciones/` | Slides | Catálogo de composiciones y generador de decks genéricos |
| `motor/` | Reports + TalentLMS | Motor de métricas, plantilla de Excel, temas por cliente y flujo mensual |
| `marca/` | Brand | Cosecha de recursos de una web, sistema visual, piezas de PowerPoint, revisión de entrega |
| `revision/` | Review | Revisión automática de PPTX, rúbrica y puntuación |
| `datos/`, `integraciones/` | Data, Integrations | Validador, ejemplos ficticios, adaptadores TalentLMS y CSV |
| `schemas/` | — | Esquemas JSON: marca, datos, dashboard, presentación |
| `diseno/`, `texto/` | Referencias | Copias con licencia de impeccable, emilkowalski y stitch-skills; humanizar-texto |

## Qué necesita cada parte

Generar PPTX, gráficas, dashboards, presentaciones y la revisión automática funciona en Windows, macOS y Linux con Python (`pip install -r requirements.txt` desde la carpeta de la skill). El render a PNG usa PowerPoint (Windows) o LibreOffice; recalcular el Excel del reporte mensual usa Excel (Windows) o LibreOffice; cosechar una web usa Chrome o Chromium. Sin ellos, todo lo demás sigue funcionando y el script dice qué falta.

Skills que complementan si están instaladas: `dataviz` (validador de paletas `validate_palette.js`), `pptx` (validación del archivo), `xlsx` y `design:design-critique` (no reemplaza a bob).
