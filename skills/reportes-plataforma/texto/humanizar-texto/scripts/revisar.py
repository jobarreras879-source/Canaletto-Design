#!/usr/bin/env python3
"""Marca en un texto los patrones típicos de IA que se pueden detectar con reglas.

Uso:
    python3 revisar.py archivo.txt|archivo.md|archivo.docx
    echo "texto" | python3 revisar.py

En un .docx cada párrafo cuenta como una línea.
Lo que marca es para revisar a mano; no todo es error.
"""
import html
import re
import sys
import zipfile

I = re.IGNORECASE

REGLAS = [
    ("Guion largo", re.compile(r"—")),
    ("Raya usada como guion", re.compile(r"\s–\s")),
    ("Comillas curvas", re.compile(r"[“”‘’]")),
    ("Emoji", re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-➿]")),
    ("Viñeta con encabezado en negrita", re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\*\*[^*]+\*\*\s*:")),
    ("Negrita (markdown)", re.compile(r"\*\*[^*\n]+\*\*")),
    ("Asunto fuera de correo", re.compile(r"^\s*asunto\s*:", I)),
    ("Advertencia didáctica", re.compile(
        r"\b(cabe (destacar|mencionar|señalar|resaltar)"
        r"|es importante (destacar|mencionar|recordar|señalar|tener en cuenta|notar)"
        r"|vale la pena (mencionar|destacar|señalar)"
        r"|es (fundamental|crucial|esencial) (tener en cuenta|recordar|destacar)"
        r"|it'?s (important|worth) (to note|noting|to remember))\b", I)),
    ("Cierre que resume", re.compile(
        r"\b(en resumen|en conclusión|en definitiva|en síntesis|para concluir|in conclusion|in summary)\b", I)),
    ("Paralelismo negativo", re.compile(
        r"\bno solo\b.{0,80}?\bsino\b|\bno se trata (solo )?de\b|\bno es solo\b"
        r"|\bnot (only|just)\b.{0,80}?\bbut\b|\bit'?s not (just )?about\b", I)),
    ("Importancia inflada", re.compile(
        r"\b(un antes y un después|testimonio de|deja(r)? (una|su) huella|juega un papel"
        r"|desempeña un papel|marca un hito|representa un hito|punto de inflexión"
        r"|plays a (vital|key|crucial|pivotal) role|stands as|serves as a testament)\b", I)),
    ("Gerundio de relleno", re.compile(
        r",\s+(destacando|resaltando|subrayando|reflejando|consolidando|fomentando|contribuyendo"
        r"|evidenciando|demostrando|garantizando|asegurando|potenciando|impulsando|posicionando"
        r"|highlighting|underscoring|emphasizing|reflecting|showcasing|fostering|ensuring"
        r"|contributing|solidifying)\b", I)),
    ("Tono de anuncio", re.compile(
        r"\b(vibrante|impresionante|de renombre|imperdible|en el corazón de|experiencia única"
        r"|sin igual|de primer nivel|nestled|breathtaking|must-visit|renowned|stunning)\b", I)),
    ("Vocabulario típico de IA", re.compile(
        r"\b(profundizar|adentr\w+|sumerg\w+|crucial(es)?|fundamental(es)?|clave|pilar(es)?|tapiz"
        r"|panorama|potenci(ar|a|an|ando)|foment(ar|a|an|ando)|robust[oa]s?|integral(es)?|sinergia"
        r"|en el ámbito de|en el mundo de|en la era digital|un sinfín de|ecosistema"
        r"|delve\w*|pivotal|tapestry|testament|underscor\w+|showcas\w+|foster\w*|intricate"
        r"|landscape|vibrant|enhanc\w+|boasts?|seamless\w*|robust|realm)\b", I)),
    ("Conector en serie al inicio", re.compile(
        r"^\s*(además|asimismo|por otro lado|en este sentido|adicionalmente"
        r"|furthermore|moreover|additionally)\b", I)),
    ("Atribución vaga", re.compile(
        r"\b(expertos (señalan|afirman|coinciden|consideran)|muchos (consideran|creen|afirman)"
        r"|diversos (estudios|expertos)|según (los )?expertos|experts (say|argue|agree)"
        r"|studies show)\b", I)),
    ("Fórmula de desafíos", re.compile(
        r"\ba pesar de (estos|sus|los) (desafíos|retos)\b|\benfrenta (varios|diversos) (desafíos|retos)\b"
        r"|\bperspectivas (futuras|a futuro)\b|\bdespite (these|its) challenges\b|\bfuture outlook\b", I)),
    ("Frase de chatbot", re.compile(
        r"¡claro\b|\bclaro!|¡por supuesto|\bpor supuesto!|\baquí tienes\b|espero que (te|le) (sirva|ayude)"
        r"|quieres que\b|tienes toda la razón|no dudes en|me indicas cuál|como modelo de lenguaje"
        r"|as an ai\b|i hope this helps|certainly!|great question", I)),
    ("Aviso de falta de datos", re.compile(
        r"\b(según la información disponible|hasta donde (tengo|se tiene) información"
        r"|no hay (datos|información) (pública|públicos|disponible)|as of my last"
        r"|based on available information)\b", I)),
    ("Plantilla sin llenar", re.compile(
        r"\[(?:tu|su|nombre|empresa|fecha|cargo|your|insert)[^\]]{0,40}\](?!\()|\b\d{4}-xx-xx\b", I)),
    ("Código del chat", re.compile(
        r"turn\d+search\d+|contentReference|oaicite|oai_citation|utm_source=|\[web:\d+\]"
        r"|grok_card|attributableIndex")),
    ("Español de España", re.compile(
        r"\b(vosotr[oa]s|vuestr[oa]s?|ordenador(es)?|habéis|tenéis|podéis|queréis)\b", I)),
]


def titulo_con_mayusculas(linea):
    m = re.match(r"^\s*#{1,6}\s+(.*)", linea)
    if not m:
        return False
    palabras = [p for p in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]+", m.group(1)) if len(p) > 3]
    resto = palabras[1:]
    return len(resto) >= 2 and all(p[0].isupper() for p in resto)


def leer(ruta):
    if ruta.lower().endswith(".docx"):
        with zipfile.ZipFile(ruta) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        lineas = []
        for parrafo in xml.split("</w:p>"):
            textos = re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", parrafo)
            lineas.append(html.unescape("".join(textos)))
        return "\n".join(lineas)
    with open(ruta, encoding="utf-8") as f:
        return f.read()


def fragmento(linea, inicio, fin, margen=35):
    a = max(0, inicio - margen)
    b = min(len(linea), fin + margen)
    texto = linea[a:b].strip()
    return ("..." if a > 0 else "") + texto + ("..." if b < len(linea) else "")


def revisar(texto):
    avisos = []
    for n, linea in enumerate(texto.splitlines(), 1):
        etiquetas_linea = set()
        if titulo_con_mayusculas(linea):
            avisos.append((n, "Título con mayúscula en cada palabra", linea.strip()))
        for etiqueta, regla in REGLAS:
            if etiqueta == "Negrita (markdown)" and "Viñeta con encabezado en negrita" in etiquetas_linea:
                continue
            for m in regla.finditer(linea):
                avisos.append((n, etiqueta, fragmento(linea, m.start(), m.end())))
                etiquetas_linea.add(etiqueta)
    return avisos


def main():
    if len(sys.argv) > 1:
        texto = leer(sys.argv[1])
    else:
        texto = sys.stdin.read()
    avisos = revisar(texto)
    for n, etiqueta, frag in avisos:
        print(f"línea {n}  [{etiqueta}]  {frag}")
    if avisos:
        print(f"\n{len(avisos)} avisos. Revisar cada uno; no todos son error.")
    else:
        print("Sin avisos. Igual leer el texto completo: la regla de tres, el tono de anuncio "
              "y los sinónimos rotativos no se detectan con reglas.")


if __name__ == "__main__":
    main()
