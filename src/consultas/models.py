# Define la forma de los datos: Query (id, question), Result (los 6 campos) y las categorías/fuentes válidas.
# Define las consultas, sus resultados y los valores permitidos.

VALID_CATEGORIES = [
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance"
]

VALID_SOURCES = [
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones"
]

VALID_RESPONSE_STATUSES = ["resolved", "needs_review"]

VALID_STATUSES = ["resolved", "needs_review", "error"]

FINAL_STATUSES = ["resolved", "needs_review"]


def create_query(query_id, question):
    return {
        "id": query_id,
        "question": question
    }


def create_result(query_id, category, status, answer, reason, sources):
    return {
        "id": query_id,
        "category": category,
        "status": status,
        "answer": answer,
        "reason": reason,
        "sources": sources
    }


def create_error(query_id, reason):
    return create_result(
        query_id,
        None,
        "error",
        None,
        reason,
        []
    )

