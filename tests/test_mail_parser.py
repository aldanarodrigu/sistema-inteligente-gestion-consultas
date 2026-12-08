# Pruebas del parser: extraer el texto de mails de ejemplo.

import unittest
from pathlib import Path
from consultas.adapters.mail_parser import extract_question

FIXTURES = Path(__file__).parent / "fixtures"


class TestMailParser(unittest.TestCase):

    def test_texto_plano(self):
        datos = (FIXTURES / "texto_plano.eml").read_bytes()

        res = extract_question(datos)

        self.assertEqual(res.strip(), "¿Cuándo es la fecha del examen?")


if __name__ == "__main__":
    unittest.main()