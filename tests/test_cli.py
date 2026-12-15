# Pruebas del orquestador: recorrido completo con un n8n simulado (sin red).

import io
import json
import tempfile
import unittest
from datetime import date
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from consultas import cli
from consultas.adapters.n8n import N8nTechnicalError


def respuesta_resuelta(webhook_url, consulta_id, question, timeout=90):
    return {
        "id": consulta_id,
        "category": "cursos",
        "status": "resolved",
        "answer": "Respuesta de prueba.",
        "reason": None,
        "sources": ["cursos"],
    }


def respuesta_derivada(webhook_url, consulta_id, question, timeout=90):
    return {
        "id": consulta_id,
        "category": "fuera_de_alcance",
        "status": "needs_review",
        "answer": None,
        "reason": "Fuera de alcance.",
        "sources": [],
    }


def n8n_caido(webhook_url, consulta_id, question, timeout=90):
    raise N8nTechnicalError("n8n apagado", consulta_id=consulta_id)


class TestCli(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.inbox = base / "inbox"
        self.inbox.mkdir()
        self.state_file = base / "data" / "state.json"
        self.config = {
            "webhook_url": "http://127.0.0.1:5678/webhook/consultas",
            "inbox_dir": str(self.inbox),
            "state_file": str(self.state_file),
        }

    def tearDown(self):
        self.tmp.cleanup()

    def escribir(self, nombre, texto):
        (self.inbox / nombre).write_text(texto, encoding="utf-8")

    def ejecutar(self, fake):
        with patch.object(cli, "enviar_consulta_n8n", side_effect=fake) as mock, \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            codigo = cli.ejecutar(dict(self.config))
        return codigo, mock

    def estado(self):
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def test_guarda_resultados_validos(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")
        codigo, _ = self.ejecutar(respuesta_resuelta)

        self.assertEqual(codigo, cli.EXIT_OK)
        self.assertEqual(self.estado()["consulta_001"]["status"], "resolved")

    def test_no_reprocesa_finalizadas(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")
        self.ejecutar(respuesta_derivada)
        _, mock = self.ejecutar(respuesta_resuelta)

        mock.assert_not_called()
        self.assertEqual(self.estado()["consulta_001"]["status"], "needs_review")

    def test_error_tecnico_se_registra_y_se_reintenta(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")

        codigo, _ = self.ejecutar(n8n_caido)
        self.assertEqual(codigo, cli.EXIT_CON_ERRORES)
        registro = self.estado()["consulta_001"]
        self.assertEqual(registro["status"], "error")
        self.assertIn("n8n apagado", registro["reason"])
        self.assertEqual(registro["attempts"], 1)

        self.ejecutar(n8n_caido)
        self.assertEqual(self.estado()["consulta_001"]["attempts"], 2)

        codigo, _ = self.ejecutar(respuesta_resuelta)
        self.assertEqual(codigo, cli.EXIT_OK)
        self.assertEqual(self.estado()["consulta_001"]["status"], "resolved")

    def test_un_solo_intento_por_ejecucion(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")
        _, mock = self.ejecutar(n8n_caido)

        self.assertEqual(mock.call_count, 1)

    def test_respuesta_fuera_de_contrato_es_error(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")

        def id_cambiado(webhook_url, consulta_id, question, timeout=90):
            respuesta = respuesta_resuelta(webhook_url, consulta_id, question)
            respuesta["id"] = "otro"
            return respuesta

        codigo, _ = self.ejecutar(id_cambiado)
        self.assertEqual(codigo, cli.EXIT_CON_ERRORES)
        self.assertIn("contrato", self.estado()["consulta_001"]["reason"])

    def test_error_no_borra_otros_resultados(self):
        self.escribir("consulta_001.txt", "¿Pregunta 1?")
        self.ejecutar(respuesta_resuelta)

        self.escribir("consulta_002.txt", "¿Pregunta 2?")
        self.ejecutar(n8n_caido)

        estados = self.estado()
        self.assertEqual(estados["consulta_001"]["status"], "resolved")
        self.assertEqual(estados["consulta_002"]["status"], "error")

    def test_archivo_vacio_es_error_sin_llamar_a_n8n(self):
        self.escribir("consulta_001.txt", "   \n")
        codigo, mock = self.ejecutar(respuesta_resuelta)

        mock.assert_not_called()
        self.assertEqual(codigo, cli.EXIT_CON_ERRORES)
        self.assertEqual(self.estado()["consulta_001"]["status"], "error")

    def test_archivo_ilegible_es_error(self):
        (self.inbox / "consulta_001.txt").write_bytes(b"\xff\xfe\xfa")
        _, mock = self.ejecutar(respuesta_resuelta)

        mock.assert_not_called()
        self.assertIn("no se pudo leer", self.estado()["consulta_001"]["reason"])

    def test_estado_corrupto_no_se_sobrescribe(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")
        self.state_file.parent.mkdir(parents=True)
        self.state_file.write_text("{ esto no es json", encoding="utf-8")

        with patch.object(cli, "enviar_consulta_n8n", side_effect=respuesta_resuelta) as mock:
            with self.assertRaises(ValueError):
                cli.ejecutar(dict(self.config))

        mock.assert_not_called()
        self.assertEqual(self.state_file.read_text(encoding="utf-8"), "{ esto no es json")

    def test_main_devuelve_codigo_fatal_con_estado_corrupto(self):
        self.state_file.parent.mkdir(parents=True)
        self.state_file.write_text("[1, 2", encoding="utf-8")
        config_path = Path(self.tmp.name) / "config.json"
        config_path.write_text(json.dumps(self.config), encoding="utf-8")

        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            codigo = cli.main(["--config", str(config_path), "--sin-correo"])

        self.assertEqual(codigo, cli.EXIT_FATAL)

    def test_url_sin_esquema_se_rechaza(self):
        self.config["webhook_url"] = "127.0.0.1:5678/webhook/consultas"

        with self.assertRaises(cli.ConfigError):
            cli.validar_config(self.config)


    def test_imap_desde_valido_se_convierte_en_fecha(self):
        self.config["imap_desde"] = "2026-12-14"

        cli.validar_config(self.config)

        self.assertEqual(cli.fecha_desde_correo(self.config), date(2026, 12, 14))

    def test_imap_desde_invalido_se_rechaza(self):
        for valor in ("14/12/2026", "2026-13-01", "", 20261214):
            with self.subTest(valor=valor):
                self.config["imap_desde"] = valor
                with self.assertRaises(cli.ConfigError):
                    cli.validar_config(self.config)

    def test_sin_imap_desde_no_filtra_por_fecha(self):
        self.assertIsNone(cli.fecha_desde_correo(self.config))

    def test_leer_solo_de_debe_ser_lista_de_direcciones(self):
        for valor in ("ana@ejemplo.com", ["sin-arroba"], [1]):
            with self.subTest(valor=valor):
                self.config["leer_solo_de"] = valor
                with self.assertRaises(cli.ConfigError):
                    cli.validar_config(self.config)

    def test_pasa_los_remitentes_a_la_descarga(self):
        config = dict(self.config, imap_host="imap.example", leer_solo_de=["ana@ejemplo.com"])
        with patch.dict("os.environ", {"IMAP_USER": "u", "IMAP_PASSWORD": "p"}), \
                patch("consultas.adapters.mail_client.download_unread", return_value=[]) as descarga:
            cli.descargar_correos(config)

        self.assertEqual(descarga.call_args.kwargs["senders"], ["ana@ejemplo.com"])

    def test_sin_correo_desactiva_las_respuestas(self):
        config_path = Path(self.tmp.name) / "config.json"
        config_path.write_text(json.dumps(dict(self.config, responder_correos=True)), encoding="utf-8")

        with patch.object(cli, "ejecutar", return_value=cli.EXIT_OK) as mock:
            cli.main(["--config", str(config_path), "--sin-correo"])

        self.assertFalse(mock.call_args.args[0]["responder_correos"])

    def test_responde_despues_de_guardar_el_estado(self):
        self.escribir("consulta_001.txt", "¿Pregunta?")
        llamadas = []
        espia = lambda config, states: llamadas.append(self.estado())

        with patch.object(cli, "responder_correos", side_effect=espia):
            self.ejecutar(respuesta_resuelta)

        self.assertEqual(llamadas[0]["consulta_001"]["status"], "resolved")

    def test_responder_correos_invalido_se_rechaza(self):
        self.config["responder_correos"] = "si"

        with self.assertRaises(cli.ConfigError):
            cli.validar_config(self.config)

    def test_responder_solo_a_debe_ser_lista_de_direcciones(self):
        for valor in ("a@ejemplo.com", ["sin-arroba"], [1]):
            with self.subTest(valor=valor):
                self.config["responder_solo_a"] = valor
                with self.assertRaises(cli.ConfigError):
                    cli.validar_config(self.config)

if __name__ == "__main__":
    unittest.main()
