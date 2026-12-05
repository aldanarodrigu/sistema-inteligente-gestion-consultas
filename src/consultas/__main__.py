"""Permite ejecutar `python -m consultas`; solo llama a main() de cli.py."""

import sys

from consultas.cli import main

if __name__ == "__main__":
    sys.exit(main())
