# Auditoría de la versión 1.0.0 y correcciones de la 1.1.0

Diagnóstico hecho el 27 de noviembre de 2026 sobre la versión 1.0.0 (commit `9fd1e47`), antes de modificar nada. Cada punto dice qué se encontró, su prioridad y qué se hizo.

## Estado de partida

- Repositorio limpio: 2 commits, sin cambios pendientes, rama `main`.
- Todo el código Python compilaba y las pruebas manuales existentes corrían (`reporte.py clientes`, galería y peor caso de gráficas).
- Sin pruebas automáticas, sin CI, sin CHANGELOG, sin archivo de dependencias, sin versión.
- `SKILL.md`: frontmatter válido (nombre correcto, descripción de 801 caracteres sin `": "`), pero 3,057 palabras (≈5,000 tokens) que se cargaban en cada activación, con el flujo mensual de TalentLMS, el diseño de marca, las gráficas y la tabla de clientes en un solo archivo.

## Hallazgos

| # | Hallazgo | Prioridad | Qué se hizo |
|---|---|---|---|
| 1 | `SKILL.md` de ≈5,000 tokens: todo se cargaba siempre | Alta | Enrutador de 1,800 tokens; los flujos pasaron a `motor/flujo_mensual.md` y `marca/flujo_diseno.md` sin perder contenido |
| 2 | La descripción solo hablaba de TalentLMS y no se activaba para dashboards ni decks de otro origen; no decía cuándo no usarla | Alta | Descripción nueva: dashboards, presentaciones, reportes, gráficas, marca y revisión; excluye interfaces web y análisis sin entregable |
| 3 | Dependencias de Windows sin alternativa: render con PowerPoint por COM, recálculo con Excel por COM, fuentes buscadas solo en `C:\Windows\Fonts`, Chrome en una ruta fija | Alta | Render con LibreOffice + PyMuPDF como alternativa; recálculo con LibreOffice; fuentes buscadas en Windows, macOS y Linux con estimación segura si faltan; Chrome, Chromium o Edge buscados en las rutas de cada sistema o en `CHROME` |
| 4 | El motor depende por completo de TalentLMS; no había forma de usar otros datos | Alta | Contrato de datos normalizado (`schemas/datos.schema.json`), validador e integraciones CSV y TalentLMS |
| 5 | Solo 21 de los 152 diseños del carrusel existían en PowerPoint, sin registro estructurado de cuáles | Alta | `graficas/catalogo.json` con metadatos de los 152; 8 tipos nuevos portados (apiladas, divergentes, cascada, bala, pendiente, histograma, dispersión, gantt) y líneas de referencia |
| 6 | El kit fallaba con datos reales incompletos: un `None` rompía columnas y líneas; los negativos dibujaban formas de alto negativo | Alta | `None` se marca "s/d" o corta la línea; negativos y datos no numéricos levantan `DatosNoValidos` con sugerencia; nada se modifica en silencio |
| 7 | Redondeo al par en los números publicados (2.5 → "2", 1.25 → "1.2") | Media | Redondeo comercial en `num`, `pct` y `numero` |
| 8 | Signo de guion en los negativos ("-2") | Baja | Signo menos tipográfico ("−2") |
| 9 | Textos fijos en español dentro de las gráficas (leyendas, "Hoy", "s/d") | Media | Tabla de textos en español, inglés y portugués; el idioma sale del perfil |
| 10 | Sin formatos por idioma ni moneda | Media | `numero`, `moneda`, `formatos(locale, moneda)` |
| 11 | La revisión de entrega solo encontraba lo mecánico básico; sin puntuación | Media | `revision/scripts/lint_pptx.py` (encimados, alineación, márgenes, letra mínima, desbordes con el ancho real de la fuente, colores fuera de marca, densidad) y `puntuar.py` con la rúbrica ponderada |
| 12 | Colores de marca repartidos entre los JSON de clientes y los temas en Python, sin esquema | Media | Perfiles de tokens con esquema (`schemas/marca.schema.json`), perfil base y tres perfiles ficticios |
| 13 | Reglas de diseño repetidas en `catalogo.md`, `aplicar_en_decks.md`, `sistema_visual.md` y el propio `SKILL.md` | Media | Reglas comunes centralizadas en `nucleo/sistema_diseno.md`; cada guía conserva solo lo propio de su formato |
| 14 | Rutas absolutas del equipo del autor en docstrings y guías | Baja | Reemplazadas por rutas relativas a la skill (el exportador ya las anonimizaba en el repositorio) |
| 15 | Copias completas de guías de terceros (≈140 archivos) que no aplican a documentos (animación, Swift, gestos) | Baja | Se conservan con su licencia porque el usuario pidió reunir esas skills; el enrutador ya no las carga y `nucleo/sistema_diseno.md` resume lo aplicable con atribución |

## Seguridad y privacidad

- Árbol y historial del repositorio revisados en busca de llaves de API, tokens, contraseñas, llaves privadas, correos personales y rutas locales: **sin hallazgos**. El historial público tiene 2 commits; el anterior con imágenes de terceros se eliminó al recrear el repositorio en la 1.0.0.
- Los datos de clientes (configuraciones, temas, logos, ejemplos, casos, evals) no salen del equipo del autor: los excluye el script que arma el repositorio, que además revisa nombres de clientes antes de terminar. Esa lista de nombres no se publica.
- Nuevo `scripts/escanear_privacidad.py` (patrones genéricos, sin nombres de clientes) que corre en cada CI sobre el árbol y el historial.
- `.gitignore` reforzado: `marcas/`, configuraciones de clientes, `.env`, salidas generadas.
- La skill no usa credenciales; `.env.example` documenta solo variables de configuración no secretas.
- El validador de datos rechaza correos y teléfonos en los datasets, y el adaptador de TalentLMS no copia nombres, correos ni el detalle por persona.

## Funcionalidades existentes conservadas

Motor de métricas y generación del reporte mensual (`motor/scripts/reporte.py`), temas por cliente, plantilla de Excel, cosecha de recursos web, kit de piezas de PowerPoint, revisión de entrega, reporte de crecimiento, carrusel de 152 diseños con votos, agentes bob, lucas y max, y las rutas de todos los scripts. Ningún comando cambió de nombre ni de lugar.
