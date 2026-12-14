# Orquesta el pipeline en orden: leer mails -> cargar estado -> elegir pendientes -> enviar a n8n -> validar -> guardar estado.
import argparse
import os
import sys
from datetime import date
from typing import Any

from consultas.adapters.inbox import leer_consultas_inbox
from consultas.adapters.n8n import N8nTechnicalError, enviar_consulta_n8n
from consultas.adapters.state_store import load_state, save_state
from consultas.config import cargar_config
from consultas.domain.selector import select_pending_queries
from consultas.domain.validator import validate_response
from consultas.models import create_error

# Códigos de salida
EXIT_OK = 0  # todas las consultas procesadas quedaron en resolved o needs_review
EXIT_CON_ERRORES = 1  # alguna consulta quedó en error (se reintenta en la próxima ejecución)
EXIT_FATAL = 2  # configuración inválida o state.json corrupto: no se procesó nada

DEFAULT_TIMEOUT = 90  # mayor que el límite de 60 s de n8n


class ConfigError(Exception):
    """La configuración no permite ejecutar el procesador."""


def validar_config(config: dict[str, Any]) -> None:
    """Comprueba la configuración antes de procesar cualquier consulta."""
    for clave in ("webhook_url", "inbox_dir", "state_file"):
        valor = config.get(clave)
        if not isinstance(valor, str) or not valor.strip():
            raise ConfigError(f"Falta '{clave}' en la configuración o no es un texto.")

    # call_n8n no convierte en WebhookError una URL sin esquema: se valida acá.
    if not config["webhook_url"].startswith(("http://", "https://")):
        raise ConfigError("'webhook_url' debe empezar con http:// o https://.")

    timeout = config.get("timeout", DEFAULT_TIMEOUT)
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ConfigError("'timeout' debe ser un número mayor que 0.")

    if "imap_desde" in config:
        fecha_desde_correo(config)


def fecha_desde_correo(config: dict[str, Any]) -> date | None:
    """Devuelve la fecha de 'imap_desde' (AAAA-MM-DD), o None si no está configurada."""
    valor = config.get("imap_desde")
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise ConfigError("'imap_desde' debe ser una fecha con formato AAAA-MM-DD.")
    try:
        return date.fromisoformat(valor.strip())
    except ValueError as exc:
        raise ConfigError(f"'imap_desde' no es una fecha válida (AAAA-MM-DD): {valor!r}") from exc


def descargar_correos(config: dict[str, Any]) -> None:
    """Baja los mails no leídos a inbox/ si hay IMAP configurado. Un fallo no detiene el procesamiento."""
    host = config.get("imap_host")
    usuario = os.environ.get("IMAP_USER")
    password = os.environ.get("IMAP_PASSWORD")

    if not host:
        return
    if not usuario or not password:
        print("Aviso: hay 'imap_host' pero faltan IMAP_USER o IMAP_PASSWORD en .env; no se bajan correos.")
        return

    # Import diferido: solo se necesita si se usa correo.
    from consultas.adapters.mail_client import MailError, download_unread

    try:
        guardados = download_unread(
            host,
            usuario,
            password,
            config["inbox_dir"],
            config.get("imap_mailbox", "INBOX"),
            since=fecha_desde_correo(config),
        )
    except MailError as exc:
        print(f"Aviso: no se pudieron bajar los correos ({exc}); se sigue con inbox/.")
        return

    print(f"Correos nuevos guardados en inbox/: {len(guardados)}")


def registrar_error(states: dict, consulta_id: str, motivo: str) -> None:
    """Guarda el estado error con un motivo útil, contando los intentos fallidos."""
    anterior = states.get(consulta_id, {})
    intentos = anterior.get("attempts", 0) + 1 if anterior.get("status") == "error" else 1

    registro = create_error(consulta_id, motivo)
    registro["attempts"] = intentos
    states[consulta_id] = registro


def procesar_consulta(consulta: dict, states: dict, config: dict[str, Any]) -> str:
    """Procesa una consulta y actualiza states. Devuelve el estado final."""
    consulta_id = consulta["id"]
    question = consulta["question"]

    if question is None:
        registrar_error(states, consulta_id, "El archivo .txt no se pudo leer (no es UTF-8 válido).")
        return "error"
    if not question.strip():
        registrar_error(states, consulta_id, "El archivo .txt está vacío.")
        return "error"

    try:
        respuesta = enviar_consulta_n8n(
            config["webhook_url"],
            consulta_id,
            question,
            timeout=config.get("timeout", DEFAULT_TIMEOUT),
        )
    except N8nTechnicalError as exc:
        registrar_error(states, consulta_id, str(exc))
        return "error"

    try:
        resultado = validate_response(respuesta, consulta_id)
    except ValueError as exc:
        registrar_error(states, consulta_id, f"La respuesta de n8n no cumple el contrato: {exc}")
        return "error"

    states[consulta_id] = resultado
    return resultado["status"]


def ejecutar(config: dict[str, Any]) -> int:
    """Recorre las consultas pendientes, guardando el estado después de cada una."""
    validar_config(config)

    # Si el estado está corrupto, load_state lanza ValueError y no se envía ni se guarda nada.
    states = load_state(config["state_file"])

    descargar_correos(config)

    consultas = leer_consultas_inbox(config["inbox_dir"])
    pendientes = select_pending_queries(consultas, states)

    print(f"Consultas en inbox: {len(consultas)} | ya finalizadas: {len(consultas) - len(pendientes)} | a procesar: {len(pendientes)}")

    resumen = {"resolved": 0, "needs_review": 0, "error": 0}

    # Un solo intento por consulta en cada ejecución (decisión D8): sin reintentos en el mismo ciclo.
    for consulta in pendientes:
        estado = procesar_consulta(consulta, states, config)
        resumen[estado] += 1

        detalle = states[consulta["id"]].get("reason") if estado != "resolved" else ""
        print(f"  {consulta['id']}: {estado}" + (f" — {detalle}" if detalle else ""))

        save_state(config["state_file"], states)

    print(
        "Resumen: "
        f"{resumen['resolved']} resolved, "
        f"{resumen['needs_review']} needs_review, "
        f"{resumen['error']} error"
    )
    if resumen["error"]:
        print("Las consultas en error se vuelven a intentar en la próxima ejecución.")
        return EXIT_CON_ERRORES

    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="processor.py",
        description="Envía las consultas de inbox/ a n8n y guarda sus estados en data/state.json.",
    )
    parser.add_argument("--config", default="config.json", help="ruta del config (por defecto config.json)")
    parser.add_argument("--sin-correo", action="store_true", help="no bajar correos aunque haya IMAP configurado")
    args = parser.parse_args(argv)

    try:
        config = cargar_config(config_path=args.config)
        if args.sin_correo:
            config.pop("imap_host", None)
        return ejecutar(config)
    except ConfigError as exc:
        print(f"Error de configuración: {exc}", file=sys.stderr)
    except ValueError as exc:
        # state.json corrupto o config.json que no es un objeto JSON
        print(f"Error: {exc}. No se procesó ninguna consulta ni se modificó el estado.", file=sys.stderr)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"Error: {exc}", file=sys.stderr)

    return EXIT_FATAL
