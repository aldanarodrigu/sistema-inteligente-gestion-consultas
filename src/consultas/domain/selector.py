# Decide qué consultas procesar: nuevas y en error (con tope de intentos); saltea resolved y needs_review.
# Selecciona las consultas que deben procesarse según su estado.

from consultas.models import FINAL_STATUSES

def should_process(query_id, states):
    if query_id not in states:
        return True

    status = states[query_id]["status"]

    if status in FINAL_STATUSES:
        return False

    return True


def select_pending_queries(queries, states):
    pending = []

    for query in queries:
        if should_process(query["id"], states):
            pending.append(query)

    return pending
