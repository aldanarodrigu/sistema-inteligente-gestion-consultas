# Carga y guarda data/state.json; si está corrupto da un error visible y no lo sobrescribe.
# Carga y guarda los estados de las consultas en un archivo JSON.

import json
from pathlib import Path


def load_state(state_file):

    path = Path(state_file)

    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as file:
            states = json.load(file)

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("El archivo de estado está corrupto")

    if not isinstance(states, dict):
        raise ValueError("El archivo de estado debe contener un diccionario")

    for query_id in states:

        result = states[query_id]

        if not isinstance(result, dict):
            raise ValueError("Registro de estado inválido")

        if "status" not in result:
            raise ValueError("El registro no contiene un estado")

        if result["status"] not in ["resolved", "needs_review", "error"]:
            raise ValueError("El registro contiene un estado no válido")

    return states


def save_state(state_file, states):

    path = Path(state_file)

    if path.exists():
        load_state(state_file)

    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(".tmp")

    with open(temporary_path, "w", encoding="utf-8") as file:
        json.dump(states, file, ensure_ascii=False, indent=4)

    temporary_path.replace(path)
