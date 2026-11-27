# Arquitectura

## Antes y después

**1.0.0:** una skill con cinco carpetas (`motor/`, `marca/`, `graficas/`, `diseno/`, `texto/`) y un `SKILL.md` que lo contenía todo. El único camino de datos era el motor de TalentLMS.

**1.1.0:** la misma skill, con módulos por responsabilidad y un `SKILL.md` que solo enruta.

```
skills/reportes-plataforma/
├── SKILL.md                 enrutador: qué leer según la tarea, reglas que valen siempre
├── nucleo/                  Core: sistema de diseño, tokens de marca, piezas compartidas, agentes
├── graficas/                Charts: kit, catálogo JSON de 152 diseños, selector, galería, peor caso
├── dashboards/              Dashboards: generador estático y guía de KPI
├── presentaciones/          Slides: catálogo de composiciones y generador de decks
├── motor/                   Reports + integración TalentLMS: métricas, Excel, temas por cliente
├── marca/                   Brand: cosecha web, sistema visual, piezas de PowerPoint
├── revision/                Review: lint de PPTX, rúbrica y puntuación
├── datos/                   Data: validador y ejemplos ficticios
├── integraciones/           Integrations: contrato, TalentLMS, CSV
├── schemas/                 marca, datos, dashboard y presentación (JSON Schema 2020-12)
├── diseno/                  copias con licencia de impeccable, emilkowalski y stitch-skills
├── texto/                   humanizar-texto y su revisor
└── agentes/                 bob, lucas y max (solo en el repositorio)
```

Fuera de la skill, en la raíz del repositorio: `tests/`, `.github/workflows/`, `docs/`, `scripts/escanear_privacidad.py`, `requirements*.txt`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`. No se instalan con la skill.

### Flujo de datos

```
TalentLMS ─► motor (reporte.py) ─► Excel + PPTX del cliente (tema propio)
     │
     └──► talentlms_a_datos.py ─┐
CSV / Excel ─► csv_a_datos.py ──┼─► dataset normalizado ─► validar_datos.py ─► dashboard.py / presentacion.py
otras (planificadas) ───────────┘                                     │
                                         perfil de marca (tokens) ────┘
                                                      ▼
                                       PPTX con gráficas nativas ─► lint_pptx.py ─► render PNG ─► puntuar.py
```

## Carga progresiva

1. **Metadatos** (siempre): nombre y descripción, ≈210 tokens.
2. **`SKILL.md`** (al activarse): ≈1,800 tokens. Tabla de tareas → archivos y reglas generales.
3. **Módulo** (según la tarea): una o dos guías de 800 a 3,300 tokens.
4. **Scripts:** se ejecutan sin cargarse en el contexto.
5. **Referencias de terceros:** solo cuando una guía lo pide.

### Evaluación del consumo (tokens estimados como caracteres / 4)

| Tarea | 1.0.0 | 1.1.0 | Cambio |
|---|---:|---:|---:|
| Activación (cuerpo de `SKILL.md`) | 4,974 | 1,806 | −64% |
| Elegir o dibujar una gráfica | 7,401 | 5,084 | −31% |
| Reporte mensual de TalentLMS | 8,059 | 7,766 | −4% |
| Revisión de un entregable | 6,409 | 4,211 | −34% |
| Rediseño de marca | 8,471 | 8,785 | +4% (suma el sistema de diseño común) |
| Dashboard | no existía | 5,276 | — |
| Presentación con datos de CSV | no existía | 5,972 | — |

El ahorro mayor está en la activación, que se paga cada vez que la skill entra en una conversación. El rediseño de marca carga un poco más porque ahora incluye las reglas comunes; a cambio, esas reglas ya no se repiten en otros archivos.

## Decisiones

**D1. Conservar el nombre `reportes-plataforma` de la skill.** El proyecto es Canaletto Design, pero cambiar el nombre de la carpeta rompería las instalaciones existentes, la memoria del autor, los agentes y las rutas de los temas de clientes. La identidad Canaletto va en la descripción, el README y los metadatos. Un cambio de nombre se haría en una versión mayor, con instrucciones de migración.

**D2. Módulos dentro de una sola skill, no varias skills.** El instalador toma cada `SKILL.md` como una skill: nueve skills separadas obligarían a instalar y actualizar nueve cosas y duplicarían reglas. Una skill con enrutador da la misma carga progresiva con un solo punto de entrada.

**D3. Carpetas existentes sin mover.** `motor/`, `marca/`, `graficas/`, `diseno/` y `texto/` conservan su lugar porque los temas de clientes, los agentes y los scripts de cada mes las referencian. Los módulos nuevos van al lado. La estructura sugerida (`modules/core`, `modules/charts`...) se adaptó a esta realidad.

**D4. Contrato de datos en JSON con esquema.** Los generadores nuevos solo leen el dataset normalizado. Una integración nueva es un adaptador que produce ese JSON; no hay que tocar los generadores. Un valor que falta es `null`, nunca 0.

**D5. El motor mensual sigue igual.** El reporte de TalentLMS tiene reglas propias (S7, plantilla de Excel, temas por cliente) que el contrato genérico no reemplaza. El adaptador `talentlms_a_datos.py` permite usar sus cifras en dashboards sin cambiar el motor.

**D6. Kit de formas propio en lugar de gráficos nativos de Office.** Las formas permiten el diseño aprobado (extremos redondeados, pistas, rótulos medidos) y son editables. Los gráficos nativos de python-pptx permiten editar los datos en la hoja, pero no el diseño; el catálogo anota el equivalente nativo de cada tipo (`grafico_nativo_office`) por si un cliente lo necesita.

**D7. Datos que no encajan: avisar, no corregir.** El kit levanta `DatosNoValidos` o marca "s/d" en lugar de recortar, rellenar o interpolar. Un dato modificado en silencio en un reporte publicado es peor que una gráfica que no se dibuja.

**D8. Puntuación conservadora y honesta.** Cada criterio toma la nota más baja entre lo automático y lo subjetivo, y un criterio sin evaluar deja el total como parcial. No se puede afirmar que un entregable cumple 90 sin la evaluación completa.

**D9. Pruebas con `unittest`.** Sin dependencias nuevas para correrlas; `pytest` también las ejecuta si está instalado.

**D10. Licencia MIT.** El autor eligió MIT para el código y la documentación propios. El archivo `LICENSE` va en la raíz y dentro de la skill, porque `npx skills` solo instala la carpeta de la skill. Las copias de terceros en `diseno/` conservan sus licencias (Apache-2.0 y MIT).

## Estado de las funcionalidades

| Estado | Funcionalidades |
|---|---|
| Implementada | Reporte mensual de TalentLMS; kit de 29 gráficas; catálogo JSON y selector; perfiles de marca con esquema; contrato de datos, validador e integraciones CSV y TalentLMS; dashboards estáticos; presentaciones genéricas (8 composiciones); lint de PPTX y puntuación; render con PowerPoint o LibreOffice; textos de gráficas en español, inglés y portugués; formatos por idioma y moneda; pruebas y CI |
| Parcial | TalentCards (procedimiento manual, sin adaptador); 6 diseños del carrusel con opciones pendientes |
| Experimental | Render con LibreOffice (las fuentes que falten se sustituyen); medición de textos sin las fuentes de Office (estimación) |
| Planificada | 60 diseños aprobados del carrusel; integraciones Excel directo, Google Sheets, SQL, CRM, ERP, API REST y Moodle; dashboards en Excel con gráficos nativos |
| Obsoleta | Ninguna |
