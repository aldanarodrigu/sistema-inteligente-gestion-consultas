# Lee los .txt de inbox/; el id de cada consulta es el nombre del archivo sin extensión.
from pathlib import Path
from typing import TypedDict


class ConsultaInbox(TypedDict):
    id: str
    question: str


def leer_consultas_inbox(inbox_dir: str | Path) -> list[ConsultaInbox]:
    """Lee los archivos .txt del directorio indicado y devuelve sus id y question."""
    directorio = Path(inbox_dir)

    if not directorio.exists():
        raise FileNotFoundError(f"No existe el directorio de entrada: {directorio}")

    if not directorio.is_dir():
        raise NotADirectoryError(f"La ruta no es un directorio válido: {directorio}")

    consultas: list[ConsultaInbox] = []

    archivos_txt = sorted(
        (ruta for ruta in directorio.iterdir() if ruta.is_file() and ruta.suffix.lower() == ".txt"),
        key=lambda ruta: ruta.name.lower(),
    )

    for archivo in archivos_txt:
        contenido = archivo.read_text(encoding="utf-8").strip()
        if not contenido:
            continue

        consultas.append(
            {
                "id": archivo.stem,
                "question": contenido,
            }
        )

    return consultas