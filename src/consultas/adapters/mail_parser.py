# Extrae solo el texto de la pregunta de un mail (sin encabezados, HTML ni adjuntos).
import email
import email.policy
import email.utils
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


# Remitentes a los que nunca se responde (sistemas automáticos).
_REMITENTES_AUTOMATICOS = ("noreply", "no-reply", "no_reply", "mailer-daemon", "postmaster")

# Encabezado que el sistema agrega a sus propias respuestas, para no procesarlas como consultas.
HEADER_RESPUESTA = "X-Centro-Horizonte-Respuesta"


def is_automatic(msg) -> bool:
    """True si el mail lo generó un sistema (respuesta automática, lista, rebote) o es una respuesta nuestra."""
    if msg.get(HEADER_RESPUESTA):
        return True
    auto = (msg.get("Auto-Submitted") or "no").strip().lower()
    if auto != "no":
        return True
    if (msg.get("Precedence") or "").strip().lower() in ("bulk", "list", "junk", "auto_reply"):
        return True
    if msg.get("List-Id") or msg.get("List-Unsubscribe"):
        return True
    _, direccion = email.utils.parseaddr(msg.get("Reply-To") or msg.get("From") or "")
    return any(marca in direccion.lower() for marca in _REMITENTES_AUTOMATICOS)


def extract_metadata(content: bytes) -> dict:
    """Datos necesarios para responder: a quién, asunto e identificadores del hilo."""
    msg = email.message_from_bytes(content, policy=email.policy.default)
    _, direccion = email.utils.parseaddr(str(msg.get("Reply-To") or msg.get("From") or ""))
    return {
        "from": direccion,
        "subject": str(msg.get("Subject") or ""),
        "message_id": str(msg.get("Message-ID") or ""),
        "references": str(msg.get("References") or ""),
        "automatic": is_automatic(msg),
    }
