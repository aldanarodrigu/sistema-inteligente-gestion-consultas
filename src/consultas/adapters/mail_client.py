# Se conecta por IMAP, baja los mails no leídos, los guarda como inbox/mail_<uid>.txt y los marca como leídos.
# Junto a cada .txt guarda mail_<uid>.json con el remitente y el hilo, para poder responder.

import email
import email.utils
import imaplib
import json
from datetime import date
from pathlib import Path

from consultas.adapters.mail_parser import extract_metadata, extract_question

# IMAP exige los meses abreviados en inglés. No se usa strftime("%b")
# porque depende del idioma del sistema (en español daría "dic").
_MESES_IMAP = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def imap_date(day: date) -> str:
    """Convierte una fecha al formato de búsqueda IMAP, por ejemplo 14-Dec-2026."""
    return f"{day.day:02d}-{_MESES_IMAP[day.month - 1]}-{day.year}"


class MailError(Exception):
    """Fallo técnico al hablar con el servidor de correo."""


def connect(host, user, password, mailbox="INBOX"):
    """Abre la conexión IMAP (SSL), hace login y selecciona la carpeta."""
    try:
        connection = imaplib.IMAP4_SSL(host)
    except OSError as exc:
        raise MailError(f"No se pudo conectar al servidor IMAP {host}: {exc}") from exc

    try:
        connection.login(user, password)
    except imaplib.IMAP4.error as exc:
        _close(connection)
        # No se incluye la contraseña en el mensaje.
        raise MailError(f"Login IMAP rechazado para el usuario {user}") from exc

    status, _ = connection.select(mailbox)
    if status != "OK":
        _close(connection)
        raise MailError(f"No se pudo abrir la carpeta {mailbox}")

    return connection


def _from_criteria(senders):
    """Arma el criterio IMAP para varios remitentes: OR FROM a (OR FROM b FROM c)."""
    if len(senders) == 1:
        return ["FROM", f'"{senders[0]}"']
    return ["OR", "FROM", f'"{senders[0]}"', *_wrap(_from_criteria(senders[1:]))]


def _wrap(criteria):
    """Agrupa un criterio compuesto entre paréntesis para usarlo dentro de un OR."""
    if criteria[0] == "OR":
        return ["(" + " ".join(criteria) + ")"]
    return criteria


def list_unread_uids(connection, since: date | None = None, senders=None):
    """Devuelve la lista de UIDs (texto) de los mails no leídos.

    Si se indica since, solo los recibidos ese día o después. IMAP compara
    solo la fecha (sin hora), según la zona horaria del servidor.
    Si se indica senders, solo los enviados por esas direcciones.
    """
    criteria = ["UNSEEN"]
    if since is not None:
        criteria += ["SINCE", imap_date(since)]
    if senders:
        criteria += _from_criteria(list(senders))

    status, data = connection.uid("search", None, *criteria)
    if status != "OK":
        raise MailError("No se pudo buscar los mails no leídos")

    if not data or not data[0]:
        return []

    return data[0].decode("ascii").split()


def fetch_raw(connection, uid):
    """Baja el mail completo en bytes SIN marcarlo como leído."""
    # BODY.PEEK evita que el servidor lo marque como leído antes de guardarlo.
    status, data = connection.uid("fetch", uid, "(BODY.PEEK[])")
    if status != "OK":
        raise MailError(f"No se pudo descargar el mail {uid}")

    for part in data:
        if isinstance(part, tuple):
            return part[1]

    raise MailError(f"El mail {uid} llegó vacío")


def metadata_path(inbox_dir, consulta_id):
    """Ruta del archivo con los datos para responder (inbox/mail_<uid>.json)."""
    return Path(inbox_dir) / f"{consulta_id}.json"


def save_mail(inbox_dir, uid, question, metadata=None):
    """Guarda la pregunta en inbox/mail_<uid>.txt y, si se pasan, los metadatos en mail_<uid>.json.

    Si el .txt ya existe, no pisa nada. Devuelve la ruta del .txt.
    """
    folder = Path(inbox_dir)
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"mail_{uid}.txt"
    if path.exists():
        return path

    # Los metadatos van primero: si existe el .txt, existen sus datos para responder.
    # inbox.py solo lee .txt, así que el .json no se toma como consulta.
    if metadata is not None:
        meta_path = metadata_path(folder, f"mail_{uid}")
        temporary_meta = meta_path.with_suffix(".jsontmp")
        temporary_meta.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary_meta.replace(meta_path)

    # Se escribe en un temporal y se renombra, para no dejar un .txt a medias.
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(question, encoding="utf-8")
    temporary_path.replace(path)

    return path


def sender_address(raw):
    """Devuelve la dirección del remitente (encabezado From) en minúsculas."""
    message = email.message_from_bytes(raw)
    return email.utils.parseaddr(message.get("From", ""))[1].strip().lower()


def mark_as_read(connection, uid):
    """Marca el mail como leído."""
    status, _ = connection.uid("store", uid, "+FLAGS", "(\\Seen)")
    if status != "OK":
        raise MailError(f"No se pudo marcar como leído el mail {uid}")


def download_unread(host, user, password, inbox_dir, mailbox="INBOX", since: date | None = None, senders=None):
    """Baja los mails no leídos a inbox_dir. Devuelve la lista de archivos guardados.

    Con since, ignora los recibidos antes de esa fecha (quedan sin tocar en el servidor).
    Con senders (lista de direcciones), solo baja los mails de esos remitentes; los demás
    quedan sin tocar. Una lista vacía no baja ningún mail.

    El orden es: bajar sin marcar -> guardar -> marcar como leído.
    Si algo falla a mitad de camino, el mail queda no leído y se baja en la próxima ejecución.
    """
    allowed = None
    if senders is not None:
        allowed = {address.strip().lower() for address in senders}
        if not allowed:
            return []

    connection = connect(host, user, password, mailbox)
    saved = []

    try:
        for uid in list_unread_uids(connection, since, sorted(allowed) if allowed else None):
            raw = fetch_raw(connection, uid)
            # IMAP compara FROM como texto parcial: se confirma la dirección exacta.
            # Si no coincide, el mail queda sin tocar (no se marca como leído).
            if allowed is not None and sender_address(raw) not in allowed:
                continue
            metadata = extract_metadata(raw)
            if metadata["automatic"]:
                # Respuestas automáticas, listas, rebotes y nuestras propias respuestas:
                # no son consultas. Se marcan como leídas para no volver a revisarlas.
                mark_as_read(connection, uid)
                continue
            # Si la pregunta queda vacía igual se guarda: el pipeline la registra
            # como error con su id, en vez de perderla sin aviso.
            question = extract_question(raw)
            saved.append(save_mail(inbox_dir, uid, question, metadata))
            mark_as_read(connection, uid)
    except (imaplib.IMAP4.error, OSError) as exc:
        raise MailError(f"Fallo durante la descarga de mails: {exc}") from exc
    finally:
        _close(connection)

    return saved


def _close(connection):
    """Cierra la sesión sin tapar el error original si el cierre también falla."""
    try:
        connection.logout()
    except (imaplib.IMAP4.error, OSError):
        pass
