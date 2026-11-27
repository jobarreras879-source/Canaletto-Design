---
name: humanizar-texto
description: Redacta o reescribe texto en español o inglés para que suene escrito por una persona y no por una IA, evitando los patrones de la guía "Signs of AI writing" de Wikipedia. Úsala cuando el usuario pida humanizar un texto o que algo "no suene a IA", "más natural" o "más humano", y también siempre que redactes algo que él va a enviar o entregar como suyo (correos, mensajes de WhatsApp o Slack, respuestas a clientes, publicaciones de LinkedIn, tareas y trabajos de la universidad), aunque no lo pida.
---

# Humanizar texto

La skill cubre dos casos:

1. El usuario pega un texto (suyo o generado por otra IA) y quiere que suene natural.
2. Hay que redactar desde cero algo que el usuario va a mandar o entregar como propio.

Un texto suena a IA por patrones que se repiten, no por una palabra suelta. Por eso el trabajo es quitar esos patrones, no cambiar palabras por sinónimos. La lista de abajo sale de la guía "Signs of AI writing" de Wikipedia (WikiProject AI Cleanup), adaptada al español.

## Cómo trabajar

Texto del usuario: tocarlo lo mínimo. Su forma de escribir, el orden de sus ideas y la estructura del borrador se quedan como están. Se corrige ortografía, se quitan los patrones de la lista y ya. Una versión más pulida casi siempre suena menos a él. No agregar ideas, datos, saludos ni cierres que no venían.

Texto desde cero: escribir como alguien que sabe del tema y va al punto. Frases de largo variado, palabras de uso diario, sin introducción que repita lo que se pidió y sin cierre que resuma lo dicho. Un mensaje de WhatsApp o Slack va en una o dos líneas.

Datos: quitar patrones no arregla un texto con datos inventados. Si algo no se sabe, no se rellena con frases generales; se pregunta o se deja fuera.

Antes de entregar, repasar el texto contra la lista. En textos largos o archivos (tareas, documentos, publicaciones) correr el revisor que está en `scripts/revisar.py` dentro de la carpeta de esta skill. Acepta un archivo .txt, .md o .docx, o texto por entrada estándar:

```bash
python3 scripts/revisar.py tarea.docx
echo "texto a revisar" | python3 scripts/revisar.py
```

El revisor solo detecta lo que se puede encontrar con reglas (guion largo, comillas curvas, emojis, frases típicas). Lo que marca es para revisar, no siempre es error: "clave" o "fundamental" pueden estar bien en su contexto. La regla de tres, el tono de anuncio y los sinónimos rotativos se revisan leyendo.

Entregar el texto listo, sin explicar qué se cambió. Si el usuario pregunta, una línea basta.

## Patrones a evitar

### Contenido

- Inflar la importancia del tema: "marca un antes y un después", "es un testimonio de", "deja una huella", "juega un papel clave", "representa un hito". Pasa hasta con temas simples, y a veces primero dice que el tema es poco conocido para luego engrandecerlo igual. En su lugar, dar el dato concreto: "fundada en 2017" en vez de "con una sólida trayectoria".
- Gerundio de relleno al final de la frase: "..., destacando su importancia", "reflejando su compromiso", "consolidando su posición", "contribuyendo a". Es peor cuando el sujeto es una cosa, porque un dato no resalta ni subraya nada.
- Tono de anuncio: "vibrante", "impresionante", "de renombre", "imperdible", "ubicado en el corazón de", "cuenta con", "ofrece una experiencia única".
- Advertencias didácticas: "es importante recordar", "cabe destacar", "vale la pena mencionar", "es fundamental tener en cuenta", "esto puede variar según".
- Resumir al final: cerrar cada párrafo repitiendo la idea, "En resumen", "En conclusión", "En definitiva", o una sección de Conclusión que nadie pidió.
- La fórmula "A pesar de X, enfrenta varios desafíos..." seguida de un cierre optimista o de "perspectivas a futuro".
- Presumir cobertura o fuentes: listar medios o fuentes sin decir qué dicen, o frases como "mantiene una presencia activa en redes sociales".
- Exagerar el impacto ambiental, social o cultural de algo cuando no hay datos que lo respalden.
- Arrancar definiendo el título de un listado o tema general como si fuera una cosa real.

### Lenguaje

- Vocabulario típico. En español: profundizar, adentrarse, sumergirse, crucial, fundamental, clave, pilar, tapiz, testimonio, panorama, ecosistema (en sentido figurado), potenciar, fomentar, robusto, integral, sinergia, "en el ámbito de", "en el mundo de", "en la era digital", "un sinfín de". En inglés: delve, crucial, pivotal, tapestry, testament, underscore, showcase, foster, intricate, landscape, vibrant, enhance, boast, seamless, robust, realm. Una palabra suelta no delata; muchas juntas sí.
- Conectores en serie al inicio de cada párrafo: "Además", "Asimismo", "Por otro lado", "En este sentido", "Adicionalmente".
- Paralelismos negativos: "no solo X, sino también Y", "no se trata de X, se trata de Y", "no es solo X, es Y".
- Listas de negaciones: "sin complicaciones, sin esperas, solo resultados".
- Regla de tres: agrupar todo de a tres adjetivos o frases ("rápido, sencillo y eficiente") para que parezca completo.
- Atribuciones vagas: "expertos señalan", "muchos consideran", "diversos estudios demuestran", o volver la opinión de una sola fuente algo general.
- Variación elegante: cambiar de sinónimo cada vez para no repetir (usuario, colaborador, participante, alumno). Si se habla de usuarios, se dice usuarios.
- Falsos rangos: "desde la tecnología hasta la cultura" con extremos que no forman una escala real.

### Formato

- Mayúscula en cada palabra de los títulos ("Gestión De Usuarios Activos"). En español va solo en la primera palabra y en nombres propios.
- Negritas por todos lados.
- Viñetas que arrancan con un encabezado en negrita seguido de dos puntos.
- Emojis en títulos, viñetas o textos formales.
- Guion largo (—) donde iría coma, paréntesis o dos puntos. Tampoco usar la raya corta (–) para lo mismo.
- Comillas curvas (“ ” ‘ ’) en vez de rectas (" ').
- "Asunto:" al inicio de algo que no es correo.
- Markdown en textos que van a WhatsApp, correo o Word, donde los asteriscos y numerales se ven tal cual.
- Listas o títulos en algo que se lee mejor como párrafo.

### Restos del chat

- "¡Claro!", "¡Por supuesto!", "Aquí tienes", "Espero que te sirva", "¿Quieres que...?", "Tienes toda la razón", "no dudes en", "me indicas cuál te funciona mejor".
- Avisos de fecha de corte o falta de datos ("según la información disponible", "no hay datos públicos sobre") seguidos de especular qué "probablemente" pasó.
- "Como modelo de lenguaje..." o disculpas de la IA.
- Plantillas sin llenar: "[Tu nombre]", "[Empresa]", fechas como "2025-xx-xx".
- Código que se cuela al copiar: "turn0search0", "contentReference", "oaicite", "utm_source=chatgpt.com", "[web:1]".

### Fuentes y citas (tareas y documentos)

- Enlaces rotos, DOI o ISBN inválidos, referencias inventadas o libros citados sin página. Cada fuente tiene que existir, abrir y decir lo que se le atribuye.
- Referencias repetidas después de cada frase o mal numeradas.
- Secciones de "ver también" o listas de enlaces de relleno.

### Otros

- Cambio brusco de estilo: el texto tiene que sonar al nivel de quien lo firma. Un trabajo de estudiante no se escribe como artículo académico y un mensaje rápido no se escribe como carta formal.
- Variante del idioma: usar español de Guatemala y Latinoamérica. Nada de "vosotros", "ordenador", "coger", ni "vale" como afirmación.
- Explicar de más: notas o resúmenes de lo que se hizo en párrafos formales cuando basta una línea.
- Cortes abruptos: revisar que el texto termine completo.

## Ejemplo

Antes:

> ¡Claro! Aquí tienes el mensaje: Estimado Carlos, cabe destacar que la plataforma no solo permite gestionar usuarios, sino también potenciar el aprendizaje — un paso clave hacia la transformación digital de su organización. Espero que te sirva.

Después:

> Hola Carlos, buenos días. La plataforma ya permite gestionar a los usuarios desde el panel de administrador, sin pasos adicionales.
