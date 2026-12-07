# Pruebas del selector: qué consultas se procesan y cuáles se saltean.
# Pruebas de selección de consultas pendientes.

import unittest

from consultas.models import create_query
from consultas.domain.selector import should_process
from consultas.domain.selector import select_pending_queries


class TestSelector(unittest.TestCase):

    def test_new_query(self):
        states = {}

        self.assertTrue(
            should_process("consulta_001", states)
        )

    def test_resolved_query(self):
        states = {
            "consulta_001": {"status": "resolved"}
        }

        self.assertFalse(
            should_process("consulta_001", states)
        )

    def test_needs_review_query(self):
        states = {
            "consulta_001": {"status": "needs_review"}
        }

        self.assertFalse(
            should_process("consulta_001", states)
        )

    def test_error_query(self):
        states = {
            "consulta_001": {"status": "error"}
        }

        self.assertTrue(
            should_process("consulta_001", states)
        )

    def test_select_pending_queries(self):
        queries = [
            create_query("consulta_001", "Pregunta 1"),
            create_query("consulta_002", "Pregunta 2"),
            create_query("consulta_003", "Pregunta 3"),
            create_query("consulta_004", "Pregunta 4")
        ]

        states = {
            "consulta_001": {"status": "resolved"},
            "consulta_002": {"status": "needs_review"},
            "consulta_003": {"status": "error"}
        }

        pending = select_pending_queries(queries, states)

        self.assertEqual(
            pending,
            [queries[2], queries[3]]
        )

    def test_empty_queries(self):
        queries = []
        states = {}

        self.assertEqual(
            select_pending_queries(queries, states),
            []
        )


if __name__ == "__main__":
    unittest.main()
