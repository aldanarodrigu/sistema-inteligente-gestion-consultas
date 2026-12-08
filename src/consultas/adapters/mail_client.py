# Se conecta por IMAP, baja los mails no leídos, los guarda como inbox/mail_<uid>.txt y los marca como leídos.

import imaplib
from pathlib import Path

from consultas.adapters.mail_parser import extract_question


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


def list_unread_uids(connection):
    """Devuelve la lista de UIDs (texto) de los mails no leídos."""
    status, data = connection.uid("search", None, "UNSEEN")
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


def save_mail(inbox_dir, uid, question):
    """Guarda la pregunta en inbox/mail_<uid>.txt. Si ya existe, no lo pisa. Devuelve la ruta."""
    folder = Path(inbox_dir)
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"mail_{uid}.txt"
    if path.exists():
        return path

    # Se escribe en un temporal y se renombra, para no dejar un .txt a medias.
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(question, encoding="utf-8")
    temporary_path.replace(path)

    return path


def mark_as_read(connection, uid):
    """Marca el mail como leído."""
    status, _ = connection.uid("store", uid, "+FLAGS", "(\\Seen)")
    if status != "OK":
        raise MailError(f"No se pudo marcar como leído el mail {uid}")


def download_unread(host, user, password, inbox_dir, mailbox="INBOX"):
    """Baja todos los mails no leídos a inbox_dir. Devuelve la lista de archivos guardados.

    El orden es: bajar sin marcar -> guardar -> marcar como leído.
    Si algo falla a mitad de camino, el mail queda no leído y se baja en la próxima ejecución.
    """
    connection = connect(host, user, password, mailbox)
    saved = []

    try:
        for uid in list_unread_uids(connection):
            raw = fetch_raw(connection, uid)
            # Si la pregunta queda vacía igual se guarda: el pipeline la registra
            # como error con su id, en vez de perderla sin aviso.
            question = extract_question(raw)
            saved.append(save_mail(inbox_dir, uid, question))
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
