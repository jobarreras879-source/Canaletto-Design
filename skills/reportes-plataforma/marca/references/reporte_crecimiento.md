# Reporte de crecimiento: resumen de la plataforma y tips (formato Cliente E)

## Cuándo
Cuando el usuario pide "datos generales de la plataforma", "tips para mejorar el crecimiento" o "ideas para aumentar el uso". También sirve para clientes con poca actividad, donde el reporte de cifras del mes dice poco.

## Insumos
- Reporte General (Training progress report) del mes. Da la foto de la plataforma: usuarios, inscripciones, cursos y niveles.
- Líneas de tiempo de varios meses, idealmente 3 o más. Dan los patrones. Junio y julio pueden venir en inglés, y `patrones_uso.py` los normaliza.
- Reporte personalizado con país, área y género, si existe.
- Preguntas al usuario:
  - Zona horaria del portal (Cliente E: Guatemala, GMT-6).
  - Funciones activas en su plan.
  - Grupo predeterminado.
  - Objetivo de la plataforma.

## Análisis (`scripts/patrones_uso.py`)
Cuenta solo alumnos y excluye administradores y la cuenta de soporte. Qué mirar en cada bloque:

| Bloque | Pregunta que responde |
|---|---|
| Inscripciones por estado | ¿El problema es terminar o empezar? Cliente E: 38% sin empezar. |
| Nunca entraron / sin ningún curso / al 100% | ¿A cuántas personas hay que activar? |
| Avance por curso y mediana de minutos | ¿Qué cursos se quedan? ¿El contenido es corto y genérico? |
| Paquete más repetido | ¿El grupo predeterminado asigna lo mismo a todos? |
| Alumnos, ingresos y finalizaciones por mes | ¿Hay temporadas o caídas? ¿Qué pasó el último mes? |
| Meses activos y "un solo día" | ¿Entran como trámite o con constancia? |
| Días y franjas horarias | ¿Cuándo conviene avisar? ¿Estudian de noche o el fin de semana? |
| Segmentos (país, área) | ¿Dónde se quedan atrás? ¿Qué segmento sirve de ejemplo? |
| Evaluaciones aprobadas / reprobadas | ¿Los exámenes miden algo? Cliente E: 80 aprobados contra 1 reprobado. |
| Lo que crearon los administradores | ¿Hay contenido nuevo que aún no llega a los alumnos? |
| Niveles de gamificación | ¿La gamificación se nota? |

## Catálogo de ideas
Cada idea se apoya en un dato que la dispara y se hace con funciones de TalentLMS. Las marcadas con ★ las eligió Cliente E.

| # | Idea | Dato que la dispara | Cómo hacerlo en TalentLMS | Meta típica |
|---|---|---|---|---|
| ★ | **Práctica con IA en Learning Playground** | Área grande con avance bajo; exámenes que no retan | Curso de 4 unidades: video con el modelo ideal, instrucciones de Role Play con un escenario concreto, tarea donde el alumno sube la retroalimentación de la IA y evaluación con casos más Practice Mode como repaso. Playground **no** se inserta como unidad: el curso guía y la tarea registra la práctica. | Área inscrita y N prácticas entregadas |
| | Más cursos propios por área con TalentCraft | Catálogo casi todo genérico o de biblioteca | TalentCraft (IA) genera el curso a partir de un tema o documento. Grow trae créditos mensuales. | Un curso propio por área |
| | Evaluaciones que midan | Casi nadie reprueba | Preguntas de casos, nota mínima real y Practice Mode | Tasa de aprobación al primer intento entre 70 y 85% |
| ★ | **Píldora semanal con aviso** | Alumnos que entran en un solo mes o un solo día | Dividir el curso en unidades de 5 a 10 minutos, asignarlas el día fuerte, notificación al asignar y recordatorio automático si no se completa en X días | Alumnos activos por mes |
| ★ | **Recuperar a quienes nunca entraron** | Muchos sin ingreso, concentrados en un país o área | Notificación automática para quien no ha ingresado, lista a cada jefe y que el segmento líder cuente qué hace distinto | Bajar a la mitad las personas sin ingreso |
| | Líderes primero | Gerencias con avance bajo | Ruta de liderazgo y supervisor de grupo con reportes de su equipo | Avance de gerencias |
| ★ | **Rutas por rol** | El grupo predeterminado asigna el mismo paquete a todos | Dejar el grupo base solo con la inducción, crear grupos por área que inscriban a su ruta y dar certificado al terminar. Grow trae 5 rutas. | Rutas activas; cada alumno en la ruta de su área |
| ★ | **Gamificación visible** | Gamificación activa pero mayoría en nivel 1; brecha grande entre segmentos | Mostrar el leaderboard, reto del mes con insignia y reconocimiento público a los 3 primeros y al país o área líder | Bajar el % de alumnos en nivel 1 |
| ★ | **App móvil** | Ingresos fuera de horario o en fin de semana; personal de campo | Instructivo con QR de la app (Android/iOS), píldoras para pantalla chica y descarga para uso sin conexión | Instructivo enviado; más ingresos fuera de horario |
| | Cerrar la inducción | Inducción por debajo del 60% | Automatización que asigne al registrarse, con fecha límite y recordatorio | % de inducción completa |

## Funciones de TalentLMS verificadas (sept/2026)
- **Learning Playground:** espacio privado de práctica con IA. Tiene Role Play (conversación por chat o voz con retroalimentación), Learn Anything (minicursos generados), Practice Mode (preguntas adaptativas) y Simulación (escenarios con decisiones).
  - Disponible en Core, Grow, Pro y Enterprise; en la página de precios, Core y Grow aparecen como versión promocional.
  - No se puede agregar como unidad de un curso.
  - Fuentes: talentlms.com/learning-playground y help.talentlms.com, artículo "How to work with Learning Playground".
- **Plan Grow** (talentlms.com/prices):
  - Incluido: 5 rutas de aprendizaje, 3 branches, TalentCraft premium (10,000 créditos/mes), automatizaciones, gamificación, reportes personalizados y Skills.
  - El límite de usuarios cambia según la fuente: confírmalo con el usuario.
- **App móvil:** Android e iOS, en talentlms.com/mobile.
- Ante la duda, búscalo en la web, cita la fuente en la respuesta y no lo presentes como hecho en el deck sin verificarlo.

## Deck
Usa `ejemplos/cliente_e/generar_pptx_cliente_e_septiembre.py` como base y cambia los colores del tema y el logo del cliente:
- 5 diapositivas de resumen;
- separador con las ideas elegidas;
- una diapositiva por idea, con su captura de talentlms.com;
- próximos pasos;
- cierre.

Las metas de los próximos pasos deben medirse con los mismos exportes el mes siguiente.
