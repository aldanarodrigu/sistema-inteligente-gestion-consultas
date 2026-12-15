# Responde por correo las consultas que llegaron por mail y ya quedaron resolved o needs_review.
# Lleva un registro (data/respuestas_enviadas.json) para no responder dos veces la misma consulta.

import json
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import make_msgid
from pathlib import Path

from consultas.adapters.mail_client import metadata_path
from consultas.adapters.mail_parser import HEADER_RESPUESTA
from consultas.models import FINAL_STATUSES

FIRMA = "Saludos,\nCentro Horizonte"

TEXTO_DERIVADA = (
    "Recibimos tu consulta. Una persona del equipo la va a revisar "
    "y te va a responder por este mismo medio."
)


class SendError(Exception):
    """Fallo técnico al enviar un correo."""


def replies_file_for(state_file) -> Path:
    """El registro de respuestas va en la misma carpeta que el estado."""
    return Path(state_file).parent / "respuestas_enviadas.json"


def load_sent(path) -> dict:
    """Carga el registro de respuestas enviadas. Si está corrupto, da un error visible."""
    path = Path(path)
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValueError(f"El registro de respuestas {path} está corrupto") from exc
    if not isinstance(data, dict):
        raise ValueError(f"El registro de respuestas {path} debe contener un diccionario")
    return data


def save_sent(path, sent: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(".tmp")
    temporary_path.write_text(json.dumps(sent, ensure_ascii=False, indent=4), encoding="utf-8")
    temporary_path.replace(path)


def reply_body(result: dict, question: str | None) -> str:
    """Texto de la respuesta. Para needs_review no se envía el motivo interno."""
    if result["status"] == "resolved":
        cuerpo = result["answer"]
    else:
        cuerpo = TEXTO_DERIVADA

    texto = f"Hola,\n\n{cuerpo}\n\n{FIRMA}\n"
    if question:
        citada = "\n".join(f"> {linea}" for linea in question.splitlines())
        texto += f"\n--- Tu consulta ---\n{citada}\n"
    return texto


def build_reply(sender: str, metadata: dict, body: str) -> EmailMessage:
    """Arma la respuesta en el mismo hilo del mail original."""
    asunto = metadata.get("subject") or "Tu consulta"
    if not asunto.lower().startswith("re:"):
        asunto = f"Re: {asunto}"

    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = metadata["from"]
    msg["Subject"] = asunto
    msg["Message-ID"] = make_msgid(domain=sender.split("@")[-1] if "@" in sender else None)
    # Marcas para que ningún sistema (ni este) responda a esta respuesta: evita bucles.
    msg["Auto-Submitted"] = "auto-replied"
    msg[HEADER_RESPUESTA] = "1"

    original_id = metadata.get("message_id")
    if original_id:
        msg["In-Reply-To"] = original_id
        msg["References"] = f"{metadata.get('references', '')} {original_id}".strip()

    msg.set_content(body)
    return msg


def is_allowed(address: str, allowed: list[str] | None) -> bool:
    """Sin lista, se responde a cualquiera. Con lista, solo a esas direcciones (sin distinguir mayúsculas)."""
    if allowed is None:
        return True
    return address.strip().lower() in {a.strip().lower() for a in allowed}


def pending_replies(states: dict, inbox_dir, sent: dict) -> list[tuple[str, dict, dict]]:
    """Consultas de mail finalizadas que todavía no se respondieron y tienen a quién responder."""
    pendientes = []
    for consulta_id, result in states.items():
        if not consulta_id.startswith("mail_") or consulta_id in sent:
            continue
        if result.get("status") not in FINAL_STATUSES:
            continue
        meta_path = metadata_path(inbox_dir, consulta_id)
        if not meta_path.exists():
            # Mails bajados antes de guardar metadatos: no se sabe a quién responder.
            continue
        try:
            metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if metadata.get("automatic") or not metadata.get("from"):
            continue
        pendientes.append((consulta_id, result, metadata))
    return pendientes


def send_pending(host, port, user, password, states, inbox_dir, replies_file,
                 allowed: list[str] | None = None) -> tuple[int, list[str]]:
    """Envía las respuestas pendientes. Devuelve (enviadas, avisos).

    Cada envío se registra apenas sale, así un fallo a mitad no provoca duplicados.
    Lo que no se pudo enviar queda pendiente para la próxima ejecución.
    Con allowed, a los demás remitentes no se les responde y quedan registrados como
    omitidos: si después se quita la lista, no reciben respuestas atrasadas.
    """
    sent = load_sent(replies_file)
    avisos = []

    pendientes = []
    for consulta_id, result, metadata in pending_replies(states, inbox_dir, sent):
        if is_allowed(metadata["from"], allowed):
            pendientes.append((consulta_id, result, metadata))
            continue
        sent[consulta_id] = {
            "to": metadata["from"],
            "status": result["status"],
            "skipped": "remitente fuera de responder_solo_a",
        }
        save_sent(replies_file, sent)
        avisos.append(f"{consulta_id}: no se responde a {metadata['from']} (no está en responder_solo_a).")

    if not pendientes:
        return 0, avisos

    enviadas = 0
    try:
        smtp = smtplib.SMTP_SSL(host, port, timeout=30)
        smtp.login(user, password)
    except (smtplib.SMTPException, OSError) as exc:
        # No se incluye la contraseña en el mensaje.
        raise SendError(f"No se pudo iniciar sesión SMTP en {host} con {user}: {exc.__class__.__name__}") from exc

    try:
        for consulta_id, result, metadata in pendientes:
            txt = Path(inbox_dir) / f"{consulta_id}.txt"
            try:
                question = txt.read_text(encoding="utf-8").strip()
            except (OSError, UnicodeDecodeError):
                question = None

            msg = build_reply(user, metadata, reply_body(result, question))
            try:
                smtp.send_message(msg)
            except (smtplib.SMTPException, OSError) as exc:
                avisos.append(f"{consulta_id}: no se pudo enviar ({exc.__class__.__name__}); se reintenta en la próxima ejecución.")
                continue

            sent[consulta_id] = {
                "to": metadata["from"],
                "status": result["status"],
                "sent_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }
            save_sent(replies_file, sent)
            enviadas += 1
    finally:
        try:
            smtp.quit()
        except (smtplib.SMTPException, OSError):
            pass

    return enviadas, avisos
