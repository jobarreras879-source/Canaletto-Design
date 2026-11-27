# Canaletto Design

Skill `reportes-plataforma` para Claude Code: reúne todo el trabajo de reportes de plataformas de capacitación (TalentLMS y TalentCards). Calcula las cifras, llena el Excel, arma el PowerPoint con la marca de cada cliente, dibuja gráficas nativas de PowerPoint y revisa diseño y texto antes de enviar.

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

## Licencias de terceros

Las guías copiadas en `diseno/` conservan su licencia: `impeccable` (Apache-2.0), `emilkowalski/skills` (MIT) y `stitch-skills` (Apache-2.0). El origen y la versión de cada una están en `skills/reportes-plataforma/diseno/FUENTES.md`. Las miniaturas de `graficas/referencias/web/echarts/` son de los ejemplos de Apache ECharts (Apache-2.0).
