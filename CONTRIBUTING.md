# Cómo contribuir

Gracias por el interés. El proyecto tiene licencia [MIT](LICENSE): al enviar un cambio aceptas que se publique bajo esa licencia. Para cambios grandes, abre primero un issue para conversar la propuesta.

## Preparar el entorno

```bash
git clone https://github.com/jobarreras879-source/Canaletto-Design
cd Canaletto-Design
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

## Reglas

1. **Nunca datos reales.** Ejemplos, pruebas y capturas usan datos ficticios, marcados como tales (`"ficticio": true`). Nada de nombres de clientes, correos, logos de terceros ni imágenes sin licencia de redistribución.
2. **No inventes funcionalidades.** El README, el catálogo (`graficas/catalogo.json`) y `docs/arquitectura.md` dicen el estado real de cada cosa: implementada, parcial, experimental o planificada.
3. **Compatibilidad.** No cambies nombres de comandos, rutas de scripts ni el nombre de la skill sin una versión mayor e instrucciones de migración.
4. **Datos que no encajan:** se informan (`DatosNoValidos`, "s/d"), nunca se corrigen en silencio.
5. **Diseño:** sigue `skills/reportes-plataforma/nucleo/sistema_diseno.md`. Una gráfica nueva sale de un diseño aprobado del carrusel o pasa por la misma revisión.
6. **Un solo `SKILL.md`.** Las guías de terceros se renombran a `guia.md` para que el instalador no las tome como skills sueltas.

## Agregar una gráfica

1. Porta el diseño del carrusel (`graficas/carrusel/catalogo_graficas.html`) a un método de `Graficas` en `graficas/scripts/graficas.py`, con validación de datos y caso vacío.
2. Actualiza `clasificar()` en `graficas/scripts/construir_catalogo.py` y regenera `graficas/catalogo.json`.
3. Agrégala a la tabla de `graficas/catalogo.md`, a la galería (`graficas/demo/demo_graficas.py`), al peor caso y a `tests/test_graficas.py`.
4. Mira el render: nada fuera de su caja, encimado ni roto.

## Agregar una integración

Sigue `skills/reportes-plataforma/integraciones/README.md`: un adaptador que produce el dataset normalizado, sin datos personales, con ejemplo ficticio y prueba.

## Antes de abrir un pull request

```bash
python -m unittest discover -s tests -v
python scripts/escanear_privacidad.py --historial
python skills/reportes-plataforma/graficas/scripts/construir_catalogo.py && git diff --exit-code -- skills/reportes-plataforma/graficas/catalogo.json
```

Anota el cambio en `CHANGELOG.md` bajo una sección `[Sin publicar]`.
