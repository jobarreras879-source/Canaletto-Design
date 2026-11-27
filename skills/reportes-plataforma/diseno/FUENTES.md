# De dónde salen las guías de diseño y texto

Copias dentro de la skill para que todo viva en un solo lugar, como pidió el usuario (25 nov 2026). Cada `SKILL.md` original se renombró a `guia.md`, para que ni Claude Code ni el instalador `npx skills` las listen como skills sueltas; el contenido no se tocó.

| Carpeta | Origen | Licencia | Versión copiada | Notas |
|---|---|---|---|---|
| `diseno/impeccable/` | https://github.com/pbakaus/impeccable | Apache-2.0 (`LICENSE` incluido) | v4.9.1, desde `~/.claude/skills/impeccable` | Solo `guia.md` y `reference/`. Sin `scripts/`: el lanzador y el detector son para web y descargan un binario. |
| `diseno/emilkowalski/` | https://github.com/emilkowalski/skills | MIT (`LICENSE` incluido) | commit `64eb3de` (15 nov 2026) | Las 20 guías completas, incluidas `apple-design`, `break-ui` y `emil-design-eng`, más `ui-cheatsheet.md` y `performance-cheatsheet.md`. |
| `diseno/stitch-skills/` | https://github.com/google-labs-code/stitch-skills | Apache-2.0 (`LICENSE` incluido) | commit `75f4696` | Los tres plugins completos (`stitch-build`, `stitch-design`, `stitch-utilities`), con `taste-design`. Sus scripts (sh, js, ts, py) son para Google Stitch y no se ejecutan desde esta skill. |
| `texto/humanizar-texto/` | Skill del usuario (`humanizar-texto.zip`) | Del usuario | 25 nov 2026 | `guia.md` y `scripts/revisar.py`. |

Las copias globales que ya existían (`~/.claude/skills/impeccable`, `apple-design`, `break-ui`, `emil-design-eng`) se dejaron en su lugar porque otros proyectos las usan y la regla global de `~/.claude/CLAUDE.md` pide `impeccable` en todo trabajo visual.

## Cómo actualizar una copia

```bash
# ejemplo con emilkowalski/skills; igual para stitch-skills
git clone --depth 1 https://github.com/emilkowalski/skills.git /tmp/emil
cp -r /tmp/emil/skills/* diseno/emilkowalski/
cp /tmp/emil/{LICENSE,README.md,ui-cheatsheet.md,performance-cheatsheet.md} diseno/emilkowalski/
find diseno/emilkowalski -name SKILL.md -execdir mv SKILL.md guia.md \;
```

Después revisa que las secciones citadas sigan en su lugar: `apple-design` §15 (tipografía) y §16 (principios), la lista de vetos de `taste-design` y `craft-floor.md` y `polish.md` de impeccable. `diseno/aplicar_en_decks.md` las cita por número y nombre.
