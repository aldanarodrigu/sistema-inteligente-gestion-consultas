# Pruebas del validador: respuestas válidas e inválidas según el contrato.
# Comprueba las reglas de validación del contrato JSON.

import unittest

from consultas.domain.validator import validate_response


class TestValidator(unittest.TestCase):

    def setUp(self):
        self.response = {
            "id": "consulta_001",
            "category": "cursos",
            "status": "resolved",
            "answer": "El curso es gratuito.",
            "reason": None,
            "sources": ["cursos"]
        }

    def test_valid_response(self):
        result = validate_response(self.response, "consulta_001")
        self.assertEqual(result, self.response)

    def test_invalid_response_type(self):
        with self.assertRaises(ValueError):
            validate_response([], "consulta_001")

    def test_missing_field(self):
        del self.response["category"]

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_id(self):
        self.response["id"] = 123

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_different_id(self):
        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_002")

    def test_invalid_category(self):
        self.response["category"] = "otros"

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_status(self):
        self.response["status"] = "error"

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_sources_type(self):
        self.response["sources"] = "cursos"

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_source(self):
        self.response["sources"] = ["horarios"]

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_source_type(self):
        self.response["sources"] = [123]

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_duplicate_sources(self):
        self.response["sources"] = ["cursos", "cursos"]

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_empty_answer(self):
        self.response["answer"] = ""

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_invalid_answer_type(self):
        self.response["answer"] = 123

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_resolved_with_reason(self):
        self.response["reason"] = "Información insuficiente"

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_resolved_without_sources(self):
        self.response["sources"] = []

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_valid_needs_review(self):
        self.response["status"] = "needs_review"
        self.response["answer"] = None
        self.response["reason"] = "Información insuficiente"

        result = validate_response(self.response, "consulta_001")

        self.assertEqual(result, self.response)

    def test_needs_review_with_answer(self):
        self.response["status"] = "needs_review"
        self.response["reason"] = "Información insuficiente"

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_needs_review_without_reason(self):
        self.response["status"] = "needs_review"
        self.response["answer"] = None

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_needs_review_empty_reason(self):
        self.response["status"] = "needs_review"
        self.response["answer"] = None
        self.response["reason"] = ""

        with self.assertRaises(ValueError):
            validate_response(self.response, "consulta_001")

    def test_out_of_scope(self):
        self.response["category"] = "fuera_de_alcance"
        self.response["status"] = "needs_review"
        self.response["answer"] = None
        self.response["reason"] = "Consulta fuera de alcance"
        self.response["sources"] = []

        result = validate_response(self.response, "consulta_001")

        self.assertEqual(result, self.response)


if __name__ == "__main__":
    unittest.main()
