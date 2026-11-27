# Canaletto Design

Skill para Claude Code (y otros agentes compatibles con [Agent Skills](https://agentskills.io)) que **diseña dashboards, presentaciones, reportes empresariales y gráficas** en PowerPoint, con formas nativas y editables y la identidad visual de cada marca.

Nació para los reportes mensuales de plataformas de capacitación (TalentLMS y TalentCards) y hoy trabaja con cualquier origen de datos a través de un contrato común: un CSV, un Excel guardado como CSV o el motor de TalentLMS producen el mismo dataset, y de ahí salen los dashboards y los decks.

![Dashboard comercial de ejemplo, con datos ficticios](docs/galeria/dashboard_comercial.png)

*Dashboard generado por la skill con datos y marca ficticios. Más ejemplos en la [galería](docs/galeria.md).*

## Objetivos

- Entregables que se leen en segundos: el título dice la conclusión y la gráfica la demuestra.
- Calidad visual constante, adaptada a la marca de cada cliente sin perder consistencia.
- Nada inventado: un dato que falta se marca, no se rellena.
- Archivos editables por el cliente: formas de PowerPoint, fuentes de Office.
- Bajo consumo de contexto: el agente carga solo el módulo de la tarea.

## Qué hace

| | Estado |
|---|---|
| Reporte mensual de TalentLMS: cifras, Excel, deck con el tema del cliente, revisión | Implementado |
| Kit de 29 gráficas nativas (columnas, barras, líneas, apiladas, divergentes, cascada, bala, pendiente, histograma, dispersión, gantt, anillos, medidores, donas, embudos, mapas de calor, treemap y más) | Implementado |
| Catálogo de 152 diseños con metadatos y votos, y selector de gráficas por objetivo | Implementado |
| Dashboards estáticos en PPTX desde una especificación JSON | Implementado |
| Presentaciones genéricas con 8 composiciones (portada, cifras, gráfica, dos gráficas, gráfica con cifras, hallazgos, sección, cierre) | Implementado |
| Perfiles de marca (design tokens) con esquema y validación de contraste y fuentes | Implementado |
| Contrato de datos normalizado, validador e integraciones CSV y TalentLMS | Implementado |
| Revisión automática de PPTX y puntuación sobre 100 con rúbrica ponderada | Implementado |
| Textos de las gráficas y formatos de número y moneda en español, inglés y portugués | Implementado |
| Render a PNG con LibreOffice en macOS y Linux | Experimental |
| TalentCards | Parcial (procedimiento manual) |
| Integraciones Excel directo, Google Sheets, SQL, CRM, ERP, API REST, Moodle | Planificado |
| Dashboards interactivos | Fuera de alcance en PPTX (se hacen como página HTML con la skill `dataviz`) |

## Arquitectura

Una sola skill con un `SKILL.md` que enruta a módulos (detalle y decisiones en [docs/arquitectura.md](docs/arquitectura.md)):

| Módulo | Carpeta | Contenido |
|---|---|---|
| Core | `nucleo/` | Sistema de diseño, perfiles de marca, piezas compartidas, agentes |
| Charts | `graficas/` | Kit, catálogo JSON, selector, carrusel de 152 diseños, galería y peor caso |
| Dashboards | `dashboards/` | Generador y guía de KPI por audiencia y dominio |
| Slides | `presentaciones/` | Composiciones y generador de decks |
| Reports | `motor/` | Motor del reporte mensual con la integración de TalentLMS |
| Brand | `marca/` | Cosecha de recursos web, sistema visual, piezas de PowerPoint |
| Review | `revision/` | Lint de PPTX, rúbrica y puntuación |
| Data, Integrations | `datos/`, `integraciones/` | Contrato, validador, adaptadores CSV y TalentLMS |
| Esquemas | `schemas/` | Marca, datos, dashboard, presentación |

Todo vive en `skills/reportes-plataforma/`. El nombre de la carpeta se conserva por compatibilidad con las instalaciones de la 1.0.

## Requisitos

| Para | Necesitas |
|---|---|
| Todo | Python 3.10 o más y `pip install -r requirements.txt` (python-pptx, openpyxl, lxml, Pillow, jsonschema) |
| Instalar con `npx` | Node.js 18 o más |
| Render a PNG (revisión visual) | PowerPoint en Windows, o LibreOffice + `pip install pymupdf` en macOS y Linux |
| Recalcular el Excel del reporte mensual | Excel en Windows o LibreOffice |
| Cosechar recursos de una web | Chrome, Chromium o Edge |

Sin las aplicaciones de la derecha, todo lo demás funciona y el script dice qué falta.

## Instalación

En la carpeta del proyecto (queda en `.claude/skills/reportes-plataforma`):

```bash
npx skills add jobarreras879-source/Canaletto-Design
```

Sin preguntas, solo para Claude Code:

```bash
npx skills add jobarreras879-source/Canaletto-Design --skill reportes-plataforma -a claude-code -y
```

Global, para todos tus proyectos: agrega `-g`. Para ver qué trae sin instalar: `npx skills add jobarreras879-source/Canaletto-Design --list`. Después instala las dependencias de Python:

```bash
pip install -r .claude/skills/reportes-plataforma/requirements.txt      # global: ~/.claude/skills/reportes-plataforma/requirements.txt
```

**Actualizar:** `npx skills update reportes-plataforma` (`-g` para la global). **Desinstalar:** `npx skills remove reportes-plataforma -y`. No hay paquete en npm: el instalador descarga desde este repositorio.

**Agentes de revisión** (bob, lucas, max): el instalador solo instala skills; cópialos a mano.

```bash
cp .claude/skills/reportes-plataforma/agentes/*.md .claude/agents/
```

Si algún día el repositorio pasa a privado, el instalador usa la autenticación de git de tu equipo (por ejemplo, `gh auth login` y el ayudante de credenciales de `gh`). No pongas tokens en la URL ni en archivos del proyecto.

## Configuración

- **Perfil de marca.** Copia `nucleo/tokens/demo_aurora.json` a `<proyecto>/marcas/<id>.json`, cambia colores, fuentes y formato, y valídalo: `python nucleo/scripts/marca.py validar <id>`. La carpeta `marcas/` queda fuera del repositorio.
- **Datos.** Convierte tus CSV al contrato con `integraciones/csv/csv_a_datos.py` ([formato](skills/reportes-plataforma/integraciones/README.md)).
- **Clientes del reporte mensual.** Copia `motor/clientes/_plantilla_cliente.json.ejemplo` a `motor/clientes/<id>.json`.
- **Variables opcionales** (`.env.example`): `REPORTE_RAIZ` (carpeta de clientes con la instalación global), `CANALETTO_RENDER` (`powerpoint` o `libreoffice`), `CANALETTO_FUENTES`, `CHROME`. Ninguna es secreta.

## Ejemplos de uso

Pídelo en lenguaje natural; la skill se activa sola:

- "Arma un dashboard comercial de octubre con `ventas.csv`, con la marca de `marcas/cliente.json`."
- "Haz una presentación ejecutiva de 6 diapositivas con estos resultados del trimestre."
- "¿Qué gráfica uso para mostrar la desviación contra presupuesto por región?"
- "El reporte de octubre de <cliente>." (reporte mensual de TalentLMS)
- "Rediseña el deck de <cliente> con los colores de su web."
- "Revisa este PPTX antes de mandarlo y dame la puntuación."

O directo por línea de comandos, desde la carpeta de la skill:

```bash
python dashboards/scripts/dashboard.py dashboards/ejemplos/aurora_comercial.json --png
python presentaciones/scripts/presentacion.py presentaciones/ejemplos/aurora_ejecutiva.json --png
python graficas/scripts/selector.py financiero --negativos
python revision/scripts/lint_pptx.py salida.pptx --perfil demo_aurora --json revision.json
python revision/scripts/puntuar.py --lint revision.json
```

## Formatos

| Entrada | Salida |
|---|---|
| Exportes de TalentLMS (xlsx, csv) | PPTX 16:9 con formas nativas y editables |
| CSV (o Excel y Google Sheets guardados como CSV), en cualquier idioma | Excel lleno (reporte mensual de TalentLMS) |
| Dataset normalizado JSON | PNG por diapositiva y hoja de contactos |
| Perfil de marca JSON | JSON de revisión y de puntuación |

## Limitaciones conocidas

- Solo PPTX 16:9 de 10 × 5.625 in. Sin dashboards en Excel con gráficos nativos.
- Sin mapas nativos: los datos por región van en barras ordenadas.
- Las gráficas son formas: se editan como formas, no como datos en una hoja. El catálogo anota el gráfico nativo de Office equivalente cuando un cliente necesita editar los datos.
- Fuera de Windows, el render con LibreOffice sustituye las fuentes que no tenga el sistema y la medición de textos usa una estimación: revisa a la vista.
- La revisión automática no juzga composición ni jerarquía: la evaluación subjetiva mirando el render sigue siendo necesaria, y la puntuación queda parcial sin ella.
- 60 diseños aprobados del carrusel aún no están en PowerPoint (lista en `graficas/catalogo.json`).

## Pruebas

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

61 pruebas: estructura y frontmatter, esquemas y JSON, cada gráfica con datos extremos, selector, datos e integraciones, perfiles, lint, puntuación, generadores, privacidad e instalación. Corren en GitHub Actions en Windows, macOS y Linux. Detalle en [docs/pruebas.md](docs/pruebas.md).

## Skills y referencias que usa

### Incluidas (con su licencia)

| Skill | Origen | Licencia | Dónde | Para qué |
|---|---|---|---|---|
| impeccable | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 | `diseno/impeccable/` | Mínimo de calidad, vicios de diseño, pasada final |
| apple-design | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/apple-design/` | Tipografía y principios de simplicidad y oficio |
| break-ui | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/break-ui/` | Prueba de peor caso |
| emil-design-eng y demás guías | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/` | Pulido |
| taste-design y stitch-skills | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | Apache-2.0 | `diseno/stitch-skills/` | Vetos de diseño |
| humanizar-texto | Skill del autor | Del autor | `texto/humanizar-texto/` | Quitar patrones de texto de IA |

Las copias conservan su licencia y contenido; cada `SKILL.md` se renombró a `guia.md` para que no se instalen como skills sueltas. Los principios que se aplican están resumidos, con atribución, en `nucleo/sistema_diseno.md`. Versión y fecha de cada copia en `diseno/FUENTES.md`.

### Complementarias (no incluidas; se usan si están instaladas)

`dataviz` (Anthropic: reglas y validador de paletas), `pptx`, `xlsx`, `skill-creator` (Anthropic) y `design:design-critique`.

### Referencias de diseño de gráficas

Los 152 diseños del carrusel se redibujaron con las reglas de la skill a partir de: [Apache ECharts](https://echarts.apache.org/examples/) (miniaturas incluidas en `graficas/referencias/web/echarts/`, Apache-2.0), [Python Graph Gallery](https://python-graph-gallery.com/), [D3 Graph Gallery](https://d3-graph-gallery.com/) y [D3](https://github.com/d3/d3), [shadcn/ui Charts](https://ui.shadcn.com/charts), [Evil Charts](https://evilcharts.com/), [ApexCharts](https://apexcharts.com/), [Chart.js](https://www.chartjs.org/), [Nivo](https://nivo.rocks/), [Recharts](https://recharts.org/), [Observable](https://observablehq.com/) y paquetes de infografías de [Freepik](https://www.freepik.com/) (no incluidos: su licencia no permite redistribuirlos).

## Licencia

[MIT](LICENSE): puedes usar, copiar, modificar y redistribuir el código y la documentación de Canaletto Design, incluso con fines comerciales, conservando el aviso de copyright. Las copias de terceros en `skills/reportes-plataforma/diseno/` conservan sus propias licencias (Apache-2.0 y MIT), incluidas junto a cada copia.

## Contribuir y seguridad

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md) · [Auditoría de la 1.1](docs/auditoria.md)
