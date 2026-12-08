# Extrae solo el texto de la pregunta de un mail (sin encabezados, HTML ni adjuntos).
import email
import email.policy
from html.parser import HTMLParser

# Etiquetas que separan bloques de texto: se reemplazan por un salto de línea.
BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"}

# Etiquetas cuyo contenido no es texto para leer.
IGNORED_TAGS = {"script", "style", "head", "title"}


class _HTMLText(HTMLParser):
    """Recorre el HTML y se queda solo con el texto visible."""

    def __init__(self):
        super().__init__()  # convert_charrefs=True: &oacute; ya llega como "ó"
        self.parts = []
        self.ignored_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in IGNORED_TAGS:
            self.ignored_depth += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in IGNORED_TAGS:
            self.ignored_depth = max(0, self.ignored_depth - 1)
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.ignored_depth == 0:
            self.parts.append(data)


def _html_to_text(html: str) -> str:
    parser = _HTMLText()
    parser.feed(html)
    parser.close()
    text = "".join(parser.parts)

    # Une los espacios repetidos de cada línea y descarta las líneas vacías.
    lines = (" ".join(line.split()) for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def extract_question(content: bytes) -> str:
    msg = email.message_from_bytes(content, policy=email.policy.default)

    body = msg.get_body(preferencelist=("plain", "html"))

    if body is None:
        return ""

    text = body.get_content()

    if body.get_content_type() == "text/html":
        text = _html_to_text(text)

    return text.strip()
