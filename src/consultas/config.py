# Carga config.json (URL de n8n, carpetas, IMAP) y .env (secretos) en un solo objeto de configuración.
import json
import os
from pathlib import Path
from typing import Any


def _cargar_dotenv(ruta_env: Path) -> None:
    """Carga variables KEY=VALUE desde .env sin sobrescribir variables ya presentes en el entorno."""
    if not ruta_env.exists() or not ruta_env.is_file():
        return

    for linea in ruta_env.read_text(encoding="utf-8").splitlines():
        texto = linea.strip()
        if not texto or texto.startswith("#") or "=" not in texto:
            continue
        clave, valor = texto.split("=", 1)
        clave = clave.strip()
        valor = valor.strip().strip('"').strip("'")
        if clave and clave not in os.environ:
            os.environ[clave] = valor


def cargar_config(
    config_path: str | Path = "config.json",
    fallback_path: str | Path = "config.example.json",
    env_path: str | Path = ".env",
) -> dict[str, Any]:
    """Carga .env y lee config.json (o config.example.json si aún no existe config.json)."""
    _cargar_dotenv(Path(env_path))

    ruta_cfg = Path(config_path)
    ruta_fallback = Path(fallback_path)

    if ruta_cfg.exists():
        archivo_a_leer = ruta_cfg
    elif ruta_fallback.exists():
        archivo_a_leer = ruta_fallback
    else:
        raise FileNotFoundError(
            f"No se encontró '{ruta_cfg}' ni '{ruta_fallback}'."
        )

    datos = json.loads(archivo_a_leer.read_text(encoding="utf-8"))
    if not isinstance(datos, dict):
        raise ValueError("El archivo de configuración debe contener un objeto JSON.")

    if os.environ.get("WEBHOOK_URL"):
        datos["webhook_url"] = os.environ["WEBHOOK_URL"]

    return datos