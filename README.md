# Canaletto Design

Skill `reportes-plataforma` para Claude Code, para **diseñar dashboards**, reportes y presentaciones de datos con la marca de cada cliente. Trae un catálogo de 152 diseños de gráficas (columnas, barras, líneas, anillos, medidores, donas, mapas de calor, embudos, cifras clave y más), un kit que las dibuja como formas nativas y editables de PowerPoint, y las guías de diseño de varias skills reunidas en un solo lugar.

Nació para los reportes mensuales de plataformas de capacitación (TalentLMS y TalentCards): calcula las cifras, llena el Excel, arma el dashboard en PowerPoint con la línea de marca del cliente y revisa diseño y texto antes de enviar.

No hay paquete en npm: la instalación descarga la skill directo de este repositorio con `npx skills`.

## Qué trae

| Carpeta | Contenido |
|---|---|
| `skills/reportes-plataforma/SKILL.md` | Instrucciones principales (flujo del reporte, diseño, gráficas, revisión) |
| `motor/` | Motor de métricas y generación: `scripts/reporte.py`, plantilla de Excel, reglas, diseño genérico |
| `marca/` | Cosecha de recursos de una web, sistema visual, piezas de PowerPoint, revisión de entrega |
| `graficas/` | Kit de gráficas `graficas.py`, catálogo, galería, carrusel de 152 diseños con votos y referencias de Apache ECharts (`graficas/referencias/`) |
| `diseno/` | Guía para aplicar diseño en decks y copias de `impeccable`, `emilkowalski/skills` (apple-design, break-ui y el resto) y `google-labs-code/stitch-skills` (con `taste-design`), con sus licencias |
| `texto/` | `humanizar-texto` y el revisor `revisar_textos.py` |
| `agentes/` | Agentes bob, lucas y max (se copian aparte, ver abajo) |

Los datos de clientes reales (configuraciones, temas de marca, logos, ejemplos y casos) **no están en el repositorio**. Cada equipo agrega los suyos en `motor/clientes/` y `motor/temas/`.

## Requisitos

- Claude Code.
- Node.js 18 o más (para instalar con `npx`) y Git.
- Python 3.10 o más con `python-pptx`, `openpyxl`, `lxml` y `Pillow`: `pip install python-pptx openpyxl lxml Pillow`.
- Windows con PowerPoint para exportar diapositivas a PNG (`reporte.py revisar`, galería de gráficas).

## Instalar

En la carpeta del proyecto (queda en `.claude/skills/reportes-plataforma`):
```bash
npx skills add jobarreras879-source/Canaletto-Design --skill reportes-plataforma -a claude-code -y
```

Global, para todos tus proyectos (queda en `~/.claude/skills/reportes-plataforma`):
```bash
npx skills add jobarreras879-source/Canaletto-Design --skill reportes-plataforma -a claude-code -g -y
```

Agrega `--copy` si prefieres copias en lugar de enlaces simbólicos (en Windows sin permisos de enlace, el instalador copia solo). Para ver qué trae el repositorio sin instalar: `npx skills add jobarreras879-source/Canaletto-Design --list`.

### Agentes

El instalador solo instala skills. Para los agentes de revisión, copia los archivos a la carpeta de agentes:
```bash
# proyecto
cp .claude/skills/reportes-plataforma/agentes/*.md .claude/agents/
# global
cp ~/.claude/skills/reportes-plataforma/agentes/*.md ~/.claude/agents/
```

## Actualizar

```bash
npx skills update reportes-plataforma        # en el proyecto
npx skills update reportes-plataforma -g     # la instalación global
```
También sirve volver a correr el comando de instalación. Revisa lo instalado con `npx skills list` (agrega `-g` para las globales).

## Desinstalar

```bash
npx skills remove reportes-plataforma -y        # del proyecto
npx skills remove reportes-plataforma -g -y     # global
```
Si copiaste los agentes, bórralos también de `.claude/agents/`.

## Uso

Abre Claude Code en la carpeta del proyecto donde están las carpetas de los clientes y pide, por ejemplo, "el reporte de octubre de <cliente>" o "rediseña el deck de <cliente> con su web". La skill se activa sola.

- Las carpetas de clientes se buscan en la raíz del proyecto (la que contiene `.claude`). Con la instalación global, la raíz es la carpeta desde donde corres los comandos; también puedes fijarla con la variable `REPORTE_RAIZ`.
- Para dar de alta un cliente, copia `motor/clientes/_plantilla_cliente.json.ejemplo` a `motor/clientes/<id>.json` (detalle en `motor/references/clientes.md`).

## Skills y referencias que usa

### Skills incluidas en este repositorio

| Skill | Origen | Licencia | Dónde está | Para qué |
|---|---|---|---|---|
| impeccable | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 | `diseno/impeccable/` | Mínimo de calidad visual, vicios de diseño y pasada final (craft-floor y polish) |
| apple-design | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/apple-design/` | Tipografía (tracking, jerarquía) y principios de simplicidad y oficio |
| break-ui | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/break-ui/` | Prueba de peor caso: datos al límite, vacíos y de un solo dato |
| emil-design-eng y las demás guías de emilkowalski | [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | `diseno/emilkowalski/` | Pulido de interfaz, cheatsheets de UI y rendimiento |
| taste-design y el resto de stitch-skills | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | Apache-2.0 | `diseno/stitch-skills/` | Vetos de diseño (sin emojis, sin negro puro, sin datos inventados) y diseño con Google Stitch |
| humanizar-texto | Skill propia del autor | Del autor | `texto/humanizar-texto/` | Quitar del texto los patrones típicos de lo escrito por IA |

Las copias conservan su licencia y su contenido original; cada `SKILL.md` se renombró a `guia.md` para que no se instalen como skills sueltas. Versión y fecha de cada copia en `skills/reportes-plataforma/diseno/FUENTES.md`.

### Skills que complementan (no incluidas; se usan si están instaladas)

| Skill | Para qué |
|---|---|
| `dataviz` (Anthropic) | Reglas de visualización de datos y validador de paletas (daltonismo, contraste) |
| `pptx` (Anthropic) | Validación y buenas prácticas de archivos PowerPoint |
| `xlsx` (Anthropic) | Trabajo extra en el Excel |
| `design:design-critique` | Crítica de diseño estructurada |
| `skill-creator` (Anthropic) | Con ella se armó y se prueba esta skill |

### Referencias de diseño de gráficas

Los 152 diseños del carrusel salieron de estas galerías, redibujados con las reglas de la skill:

- [Apache ECharts](https://echarts.apache.org/examples/) ([repositorio](https://github.com/apache/echarts)). Sus miniaturas van en `graficas/referencias/web/echarts/` (Apache-2.0).
- [Python Graph Gallery](https://python-graph-gallery.com/) (crestas o ridgeline).
- [D3 Graph Gallery](https://d3-graph-gallery.com/) ([repositorio](https://github.com/holtzy/D3-graph-gallery)) y [D3](https://github.com/d3/d3).
- [shadcn/ui Charts](https://ui.shadcn.com/charts) ([repositorio](https://github.com/shadcn-ui/ui)) y [Evil Charts](https://evilcharts.com/).
- [ApexCharts](https://apexcharts.com/) ([repositorio](https://github.com/apexcharts/apexcharts.js)).
- [Chart.js](https://www.chartjs.org/) ([repositorio](https://github.com/chartjs/Chart.js)).
- [Nivo](https://nivo.rocks/) ([repositorio](https://github.com/plouc/nivo)).
- [Recharts](https://recharts.org/) ([repositorio](https://github.com/recharts/recharts)).
- [Observable](https://observablehq.com/).
- Paquetes de infografías de [Freepik](https://www.freepik.com/). No se incluyen en el repositorio porque su licencia no permite redistribuirlos.
