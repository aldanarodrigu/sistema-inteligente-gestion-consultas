"""Punto de entrada: se ejecuta con `python processor.py` y llama a main() de consultas/cli.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from consultas.cli import main  # noqa: E402  (va después de ajustar el path)

if __name__ == "__main__":
    sys.exit(main())
