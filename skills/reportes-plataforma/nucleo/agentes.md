# Agentes y roles

La skill tiene tres agentes (archivos en `agentes/` del repositorio, que se copian a `.claude/agents/`). Los ocho roles de un equipo de diseño de datos se reparten entre ellos y el trabajo principal, sin crear agentes que hagan lo mismo.

| Rol | Quién lo cubre | Cuándo |
|---|---|---|
| Design Director (dirección visual) | **bob** (Opus, alto): decide qué cambio vale la pena | Una vez por entregable, después de generar y antes de max; o cuando el usuario pide "mejorar" |
| Data Analyst (análisis y validación) | Trabajo principal + `datos/scripts/validar_datos.py`; **max** verifica al final | Siempre, antes de dibujar |
| Chart Specialist | Trabajo principal con `graficas/scripts/selector.py` y el catálogo | Al elegir o cambiar una gráfica |
| Presentation Designer | Trabajo principal con `presentaciones/` o el tema del cliente | Al construir |
| Brand Specialist | Trabajo principal con `marca/` y el perfil de tokens; **lucas** (Sonnet, alto) para imágenes | Al diseñar con una marca nueva; lucas solo si bob aprobó una imagen |
| Editorial Reviewer | `texto/revisar_textos.py` + humanizar-texto en el trabajo principal | Al escribir títulos, lecturas y hallazgos |
| Accessibility Reviewer | `revision/scripts/lint_pptx.py` + `nucleo/scripts/marca.py validar` | En cada revisión automática |
| Quality Assurance | **max** (Opus, extra alto): veredicto final | Una sola vez, al final |

## Según la complejidad

| Tarea | Agentes |
|---|---|
| Una gráfica o un ajuste puntual | Ninguno: selector, kit y lint |
| Dashboard o deck genérico | Ninguno durante la construcción; bob si el usuario pide mejorar el diseño |
| Reporte mensual de un cliente | bob una vez y max una vez (`marca/references/criterio_de_valor.md`) |
| Rediseño de marca | bob para decidir, lucas si hace falta una imagen, max al final |

Los créditos son limitados: no se llama a un agente para algo que una comprobación automática ya resuelve, y nunca dos veces para lo mismo.

## Sin subagentes

Si la plataforma no admite subagentes, el flujo es el mismo en una sola conversación: haz la revisión de bob leyendo `agentes/bob.md` y siguiéndolo con su mirada (qué cambio vale la pena), y la de max leyendo `agentes/max.md` al final. Escribe la evaluación en `evaluacion.json` (`revision/rubrica.md`).
