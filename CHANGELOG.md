# Cambios

Formato de [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [versionado semántico](https://semver.org/lang/es/): MAYOR cuando un cambio rompe el uso existente, MENOR cuando agrega funciones compatibles, PARCHE para correcciones.

## [1.1.0] - 2026-11-27

Arquitectura modular, independencia de TalentLMS, más gráficas, dashboards, presentaciones genéricas, revisión automática y pruebas. Compatible con la 1.0.0: ningún comando ni ruta cambió.

### Agregado
- `SKILL.md` como enrutador con carga progresiva: tabla de tareas → archivos; 64% menos tokens al activarse.
- Módulos `nucleo/` (sistema de diseño, tokens, composición, agentes), `dashboards/`, `presentaciones/`, `revision/`, `datos/`, `integraciones/` y `schemas/`.
- Sistema de diseño central (`nucleo/sistema_diseno.md`) con las reglas de jerarquía, retícula, tipografía, color, densidad, gráficas, iconografía, accesibilidad y consistencia, y la tabla de patrones genéricos que se evitan.
- Perfiles de marca con esquema (`schemas/marca.schema.json`): perfil base y tres perfiles ficticios (Aurora Logística, Bosque Educación, Norte Analítica). Validador de contraste, fuentes y lienzo.
- Contrato de datos normalizado (`schemas/datos.schema.json`), validador (`validar_datos.py`) e integraciones CSV y TalentLMS.
- Kit de gráficas: `apiladas`, `divergentes`, `cascada`, `bala`, `pendiente`, `histograma`, `dispersion`, `gantt` y líneas de referencia (meta o promedio) en `columnas`.
- Formatos por idioma y moneda (`numero`, `moneda`, `formatos`) y textos fijos de las gráficas en español, inglés y portugués.
- `graficas/catalogo.json`: los 152 diseños con categoría, casos de uso, datos, accesibilidad, ejemplo, estado y limitaciones. Selector de gráficas por objetivo y forma de los datos.
- Generador de dashboards estáticos y generador de presentaciones con 8 composiciones; ejemplos con datos ficticios.
- Revisión automática de PPTX (`lint_pptx.py`) y puntuación con la rúbrica ponderada (`puntuar.py`).
- Render a PNG con LibreOffice y PyMuPDF en macOS y Linux; recálculo del Excel con LibreOffice fuera de Windows.
- Licencia MIT (`LICENSE`, también dentro de la skill para que viaje con la instalación); las copias de terceros conservan las suyas.
- Pruebas automáticas (61), GitHub Actions en Windows, macOS y Linux, escáner de privacidad, galería pública en `docs/`.

### Cambiado
- Descripción de la skill: cubre dashboards, presentaciones y revisión, y dice cuándo no usarla.
- Los flujos del reporte mensual y del diseño de marca pasaron de `SKILL.md` a `motor/flujo_mensual.md` y `marca/flujo_diseno.md`, sin perder contenido.
- **Redondeo comercial** en `num`, `pct` y `numero` (2.5 → "3"; antes "2"). Puede cambiar el último dígito de cifras que terminaban exactamente en .5.
- Los negativos se escriben con el signo menos tipográfico ("−2").
- `columnas`, `barras` y `linea` validan los datos: `None` se marca "s/d" o corta la línea; negativos o textos donde no caben levantan `DatosNoValidos`.

### Corregido
- Búsqueda de fuentes y de Chrome solo en rutas de Windows.
- Línea con negativos: el eje no pasaba por cero y el área se rellenaba hasta el fondo.

## [1.0.0] - 2026-11-25

Primera versión pública: skill `reportes-plataforma` que reúne `reporte-mensual`, `presentaciones-de-marca`, las guías de impeccable, emilkowalski/skills y stitch-skills (con taste-design) y humanizar-texto; kit de 21 gráficas nativas; carrusel de 152 diseños con votos; agentes bob, lucas y max; instalación con `npx skills`.
