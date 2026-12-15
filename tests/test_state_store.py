# Pruebas del estado: archivo inexistente, guardado correcto y archivo corrupto.
# Comprueba la carga y el almacenamiento de estados.

import unittest
import os

from consultas.adapters.state_store import load_state
from consultas.adapters.state_store import save_state


class TestStateStore(unittest.TestCase):

    def setUp(self):
        self.state_file = "tests/state_test.json"

        if os.path.exists(self.state_file):
            raise ValueError("El archivo de prueba ya existe")

        self.states = {
            "consulta_001": {
                "id": "consulta_001",
                "category": "cursos",
                "status": "resolved",
                "answer": "El curso es gratuito.",
                "reason": None,
                "sources": ["cursos"]
            }
        }

    def tearDown(self):
        if os.path.exists(self.state_file):
            os.remove(self.state_file)

    def test_missing_state_file(self):
        self.assertEqual(load_state(self.state_file), {})

    def test_save_state(self):
        save_state(self.state_file, self.states)

        self.assertTrue(os.path.exists(self.state_file))

    def test_load_state(self):
        save_state(self.state_file, self.states)

        result = load_state(self.state_file)

        self.assertEqual(result, self.states)

    def test_preserve_previous_results(self):
        save_state(self.state_file, self.states)

        states = load_state(self.state_file)

        states["consulta_002"] = {
            "id": "consulta_002",
            "category": None,
            "status": "error",
            "answer": None,
            "reason": "Fallo de conexión",
            "sources": []
        }

        save_state(self.state_file, states)

        result = load_state(self.state_file)

        self.assertEqual(len(result), 2)
        self.assertEqual(result["consulta_001"],
                         self.states["consulta_001"])
        self.assertEqual(result["consulta_002"]["status"], "error")

    def test_corrupt_json(self):
        with open(self.state_file, "w", encoding="utf-8") as file:
            file.write("JSON incorrecto")

        with self.assertRaises(ValueError):
            load_state(self.state_file)

    def test_preserve_corrupt_file(self):
        with open(self.state_file, "w", encoding="utf-8") as file:
            file.write("JSON incorrecto")

        with self.assertRaises(ValueError):
            save_state(self.state_file, self.states)

        with open(self.state_file, "r", encoding="utf-8") as file:
            content = file.read()

        self.assertEqual(content, "JSON incorrecto")

    def test_invalid_state_structure(self):
        with open(self.state_file, "w", encoding="utf-8") as file:
            file.write("[]")

        with self.assertRaises(ValueError):
            load_state(self.state_file)

    def test_invalid_status(self):
        with open(self.state_file, "w", encoding="utf-8") as file:
            file.write('{"consulta_001": {"status": "pendiente"}}')

        with self.assertRaises(ValueError):
            load_state(self.state_file)


if __name__ == "__main__":
    unittest.main()
