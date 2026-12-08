# Pruebas del parser: extraer el texto de mails de ejemplo.

import unittest
from pathlib import Path
from consultas.adapters.mail_parser import extract_question

FIXTURES = Path(__file__).parent / "fixtures"


class TestMailParser(unittest.TestCase):

    def test_texto_plano(self):
        datos = (FIXTURES / "texto_plano.eml").read_bytes()

        res = extract_question(datos)

        self.assertEqual(res, "¿Cuándo es la fecha del examen?")

    def test_html(self):
        datos = (FIXTURES / "html.eml").read_bytes()

        res = extract_question(datos)

        self.assertEqual(res, "Hola,\n¿Programación Inicial tiene costo?\nGracias.")


if __name__ == "__main__":
    unittest.main()
