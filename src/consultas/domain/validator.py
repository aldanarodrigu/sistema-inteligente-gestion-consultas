# Valida que la respuesta de n8n cumpla el contrato de 6 campos; si no cumple, la consulta queda en error.
# Valida las respuestas de n8n según el contrato JSON del proyecto.

from consultas.models import VALID_CATEGORIES
from consultas.models import VALID_SOURCES
from consultas.models import VALID_RESPONSE_STATUSES


def validate_response(response, query_id):

    if not isinstance(response, dict):
        raise ValueError("La respuesta debe ser un diccionario")

    required_fields = [
        "id",
        "category",
        "status",
        "answer",
        "reason",
        "sources"
    ]

    for field in required_fields:
        if field not in response:
            raise ValueError(f"Falta el campo obligatorio {field}")

    if not isinstance(response["id"], str):
        raise ValueError("El identificador debe ser texto")

    if response["id"] != query_id:
        raise ValueError("El identificador no coincide")

    if response["category"] not in VALID_CATEGORIES:
        raise ValueError("Categoría no válida")

    if response["status"] not in VALID_RESPONSE_STATUSES:
        raise ValueError("Estado no válido")

    sources = response["sources"]

    if not isinstance(sources, list):
        raise ValueError("Las fuentes deben ser una lista")

    checked_sources = []

    for source in sources:
        if not isinstance(source, str):
            raise ValueError("Cada fuente debe ser texto")

        if source not in VALID_SOURCES:
            raise ValueError("Fuente no válida")

        if source in checked_sources:
            raise ValueError("Existen fuentes duplicadas")

        checked_sources.append(source)

    if response["status"] == "resolved":

        if not isinstance(response["answer"], str):
            raise ValueError("La respuesta debe ser texto")

        if not response["answer"].strip():
            raise ValueError("La respuesta no puede estar vacía")

        if response["reason"] is not None:
            raise ValueError("El motivo debe ser None")

        if len(sources) == 0:
            raise ValueError("Debe existir al menos una fuente")

        # Regla propia (D7): una consulta fuera de alcance se deriva, no se resuelve.
        if response["category"] == "fuera_de_alcance":
            raise ValueError("Una consulta fuera_de_alcance no puede estar resolved")

    elif response["status"] == "needs_review":

        if response["answer"] is not None:
            raise ValueError("La respuesta debe ser None")

        if not isinstance(response["reason"], str):
            raise ValueError("El motivo debe ser texto")

        if not response["reason"].strip():
            raise ValueError("El motivo no puede estar vacío")

    return response
