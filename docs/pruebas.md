# Pruebas

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v          # o: python -m pytest tests
python scripts/escanear_privacidad.py --historial
```

| Archivo | Qué cubre | Tipo |
|---|---|---|
| `tests/test_estructura.py` | Frontmatter de `SKILL.md` (nombre, descripción, compatibilidad, versión), un solo `SKILL.md` instalable, rutas de la tabla de tareas y de las guías propias | Validación de referencias |
| `tests/test_json.py` | Todos los JSON se leen; esquemas válidos; perfiles, datasets y especificaciones cumplen su esquema; catálogo de 152 diseños con metadatos, funciones existentes, rechazados sin función y JSON al día con el carrusel | Esquemas, YAML/JSON |
| `tests/test_graficas.py` | Cada función del kit con datos típicos, vacíos, de un dato y extremos (nombres largos, cifras de 6 dígitos, negativos, nulos, porcentajes de 0 y 135%), sin salir del lienzo según la revisión automática; fondo oscuro; textos en inglés; datos que no encajan levantan `DatosNoValidos` y no se modifican; formatos por idioma y moneda; redondeo comercial | Unitarias y peor caso |
| `tests/test_modulos.py` | Selector (escenarios, sinónimos, nunca funciones inexistentes); CSV con locales y vacíos; validador sin mutar datos, con datos personales y porcentajes; adaptador TalentLMS sin datos personales; perfiles de marca y su revisión; lint con defectos sembrados; puntuación parcial y completa; dashboards y presentaciones de ejemplo sin errores; rechazo de dashboard interactivo y de demasiados KPI; motor importable | Integración y generación de documentos |
| `tests/test_repositorio.py` | Escaneo de privacidad; sin configuraciones de clientes; instalación con `npx skills` (lista, instala, corre un script desde la copia instalada) | Seguridad e instalación |

La prueba de instalación necesita Node.js y red: corre con `CANALETTO_PRUEBA_NPX=1`. Para probar una copia instalada o la carpeta de trabajo: `CANALETTO_SKILL=<carpeta de la skill>`.

## Regresión visual

Las pruebas automáticas comprueban límites, encimados, letra y desbordes, pero no el aspecto. La regresión visual es manual y se apoya en imágenes generadas:

```bash
python skills/reportes-plataforma/graficas/demo/demo_graficas.py --png
python skills/reportes-plataforma/graficas/demo/peor_caso_graficas.py
python docs/galeria/generar_galeria.py
```

Compara las imágenes con las de `docs/galeria/` y con las de `graficas/galeria/` antes de publicar un cambio del kit. El render usa PowerPoint (Windows) o LibreOffice (macOS, Linux); en CI no se renderiza.
