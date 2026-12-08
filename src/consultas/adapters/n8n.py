# Envía la consulta a n8n usando http_client.py; si n8n falla, lo informa como error técnico.
from typing import Any

from http_client import WebhookError, call_n8n


class N8nTechnicalError(Exception):
    """Error técnico al comunicarse con el webhook de n8n."""

    def __init__(self, message: str, *, consulta_id: str, cause: Exception | None = None):
        super().__init__(message)
        self.consulta_id = consulta_id
        self.__cause__ = cause


def enviar_consulta_n8n(
    webhook_url: str,
    consulta_id: str,
    question: str,
    timeout: int = 90,
) -> dict[str, Any]:
    """Envía la consulta a n8n y convierte cualquier fallo en N8nTechnicalError."""
    payload = {
        "id": consulta_id,
        "question": question,
    }

    try:
        return call_n8n(webhook_url=webhook_url, payload=payload, timeout=timeout)
    except WebhookError as exc:
        raise N8nTechnicalError(
            f"Error técnico en webhook n8n para '{consulta_id}': {exc}",
            consulta_id=consulta_id,
            cause=exc,
        ) from exc
    except Exception as exc:
        raise N8nTechnicalError(
            f"Fallo inesperado al llamar a n8n para '{consulta_id}': {exc}",
            consulta_id=consulta_id,
            cause=exc,
        ) from exc