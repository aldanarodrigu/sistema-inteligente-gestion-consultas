# Pruebas del parser: extraer el texto de mails de ejemplo.

import unittest
from pathlib import Path
from consultas.adapters.mail_parser import HEADER_RESPUESTA, extract_metadata, extract_question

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


def armar_mail(**encabezados):
    lineas = [f"{k.replace('_', '-')}: {v}" for k, v in encabezados.items()]
    return ("\n".join(lineas) + "\nContent-Type: text/plain; charset=utf-8\n\nHola").encode("utf-8")


class TestMetadatos(unittest.TestCase):

    def test_remitente_y_asunto(self):
        meta = extract_metadata((FIXTURES / "texto_plano.eml").read_bytes())

        self.assertEqual(meta["from"], "alumno@ejemplo.com")
        self.assertEqual(meta["subject"], "Duda")
        self.assertFalse(meta["automatic"])

    def test_usa_reply_to_y_message_id(self):
        meta = extract_metadata(armar_mail(
            From="Ana <ana@ejemplo.com>", Reply_To="ana.otra@ejemplo.com",
            Subject="Hola", Message_ID="<x1@ejemplo.com>"))

        self.assertEqual(meta["from"], "ana.otra@ejemplo.com")
        self.assertEqual(meta["message_id"], "<x1@ejemplo.com>")

    def test_detecta_mails_automaticos(self):
        casos = {
            "auto-submitted": dict(From="a@ejemplo.com", Auto_Submitted="auto-replied"),
            "respuesta propia": {"From": "a@ejemplo.com", HEADER_RESPUESTA: "1"},
            "noreply": dict(From="noreply@banco.com"),
            "lista": dict(From="a@ejemplo.com", List_Id="<lista.ejemplo.com>"),
            "masivo": dict(From="a@ejemplo.com", Precedence="bulk"),
        }
        for nombre, encabezados in casos.items():
            with self.subTest(nombre):
                self.assertTrue(extract_metadata(armar_mail(**encabezados))["automatic"])

if __name__ == "__main__":
    unittest.main()
