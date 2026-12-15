# Pruebas de las respuestas por correo con un servidor SMTP simulado (sin red).

import json
import smtplib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultas.adapters import mail_sender
from consultas.adapters.mail_parser import HEADER_RESPUESTA

RESUELTA = {
    "id": "mail_1", "category": "cursos", "status": "resolved",
    "answer": "Programación Inicial es gratuito.", "reason": None, "sources": ["cursos"],
}
DERIVADA = {
    "id": "mail_2", "category": "inscripciones", "status": "needs_review",
    "answer": None, "reason": "Motivo interno que no debe llegar a la persona.", "sources": [],
}
META = {
    "from": "persona@ejemplo.com", "subject": "Consulta", "message_id": "<abc@ejemplo.com>",
    "references": "", "automatic": False,
}


class SmtpFalso:
    """Imita smtplib.SMTP_SSL: registra los mensajes y puede fallar con ciertos destinatarios."""

    instancias = []

    def __init__(self, host, port, timeout=None, falla_para=(), falla_login=False):
        self.enviados = []
        self.falla_para = falla_para
        self.falla_login = falla_login
        SmtpFalso.instancias.append(self)

    def login(self, user, password):
        if self.falla_login:
            raise smtplib.SMTPAuthenticationError(535, b"rechazado")

    def send_message(self, msg):
        if msg["To"] in self.falla_para:
            raise smtplib.SMTPRecipientsRefused({msg["To"]: (550, b"no")})
        self.enviados.append(msg)

    def quit(self):
        pass


class ArmadoTest(unittest.TestCase):
    def test_resuelta_envia_la_respuesta_y_cita_la_consulta(self):
        texto = mail_sender.reply_body(RESUELTA, "¿Tiene costo?")
        self.assertIn("Programación Inicial es gratuito.", texto)
        self.assertIn("> ¿Tiene costo?", texto)

    def test_derivada_no_envia_el_motivo_interno(self):
        texto = mail_sender.reply_body(DERIVADA, "¿Puedo pagar en cuotas?")
        self.assertIn(mail_sender.TEXTO_DERIVADA, texto)
        self.assertNotIn("Motivo interno", texto)

    def test_respuesta_en_el_mismo_hilo_y_marcada_como_automatica(self):
        msg = mail_sender.build_reply("centro@gmail.com", META, "cuerpo")
        self.assertEqual(msg["To"], "persona@ejemplo.com")
        self.assertEqual(msg["Subject"], "Re: Consulta")
        self.assertEqual(msg["In-Reply-To"], "<abc@ejemplo.com>")
        self.assertEqual(msg["References"], "<abc@ejemplo.com>")
        self.assertEqual(msg["Auto-Submitted"], "auto-replied")
        self.assertEqual(msg[HEADER_RESPUESTA], "1")

    def test_no_duplica_re_en_el_asunto(self):
        msg = mail_sender.build_reply("c@gmail.com", dict(META, subject="RE: Consulta"), "x")
        self.assertEqual(msg["Subject"], "RE: Consulta")


class EnvioTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.inbox = base / "inbox"
        self.inbox.mkdir()
        self.registro = base / "data" / "respuestas_enviadas.json"
        SmtpFalso.instancias = []

    def tearDown(self):
        self.tmp.cleanup()

    def mail(self, consulta_id, pregunta, meta=META):
        (self.inbox / f"{consulta_id}.txt").write_text(pregunta, encoding="utf-8")
        (self.inbox / f"{consulta_id}.json").write_text(json.dumps(meta), encoding="utf-8")

    def enviar(self, states, allowed=None, **smtp_kwargs):
        fabrica = lambda host, port, timeout=None: SmtpFalso(host, port, timeout, **smtp_kwargs)
        with patch.object(mail_sender.smtplib, "SMTP_SSL", side_effect=fabrica):
            return mail_sender.send_pending("smtp", 465, "centro@gmail.com", "clave",
                                            states, self.inbox, self.registro, allowed)

    def test_responde_solo_mails_finalizados_con_metadatos(self):
        self.mail("mail_1", "¿Costo?")
        self.mail("mail_2", "¿Cuotas?", dict(META, **{"from": "otra@ejemplo.com"}))
        (self.inbox / "mail_3.txt").write_text("sin metadatos", encoding="utf-8")
        self.mail("mail_4", "en error")
        self.mail("mail_5", "automático", dict(META, automatic=True))
        states = {
            "mail_1": RESUELTA, "mail_2": DERIVADA,
            "mail_3": dict(RESUELTA, id="mail_3"),
            "mail_4": {"id": "mail_4", "status": "error"},
            "mail_5": dict(RESUELTA, id="mail_5"),
            "consulta_001": dict(RESUELTA, id="consulta_001"),
        }

        enviadas, avisos = self.enviar(states)

        self.assertEqual((enviadas, avisos), (2, []))
        destinos = [m["To"] for m in SmtpFalso.instancias[0].enviados]
        self.assertEqual(destinos, ["persona@ejemplo.com", "otra@ejemplo.com"])
        self.assertEqual(set(json.loads(self.registro.read_text())), {"mail_1", "mail_2"})

    def test_no_responde_dos_veces(self):
        self.mail("mail_1", "¿Costo?")
        self.enviar({"mail_1": RESUELTA})

        enviadas, _ = self.enviar({"mail_1": RESUELTA})

        self.assertEqual(enviadas, 0)
        self.assertEqual(len(SmtpFalso.instancias), 1)  # la segunda vez ni se conecta

    def test_un_envio_fallido_queda_pendiente_y_no_frena_los_demas(self):
        self.mail("mail_1", "¿Costo?", dict(META, **{"from": "falla@ejemplo.com"}))
        self.mail("mail_2", "¿Cuotas?")

        enviadas, avisos = self.enviar({"mail_1": RESUELTA, "mail_2": DERIVADA},
                                       falla_para=("falla@ejemplo.com",))

        self.assertEqual(enviadas, 1)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(set(json.loads(self.registro.read_text())), {"mail_2"})

    def test_login_rechazado_da_error_sin_registrar_nada(self):
        self.mail("mail_1", "¿Costo?")

        with self.assertRaises(mail_sender.SendError) as ctx:
            self.enviar({"mail_1": RESUELTA}, falla_login=True)

        self.assertNotIn("clave", str(ctx.exception))
        self.assertFalse(self.registro.exists())

    def test_registro_corrupto_da_error_visible(self):
        self.registro.parent.mkdir(parents=True)
        self.registro.write_text("{ roto", encoding="utf-8")
        self.mail("mail_1", "¿Costo?")

        with self.assertRaises(ValueError):
            self.enviar({"mail_1": RESUELTA})


    def test_con_lista_solo_responde_a_los_permitidos(self):
        self.mail("mail_1", "¿Costo?", dict(META, **{"from": "Prueba@Ejemplo.com"}))
        self.mail("mail_2", "¿Cuotas?", dict(META, **{"from": "desconocido@ejemplo.com"}))
        states = {"mail_1": RESUELTA, "mail_2": DERIVADA}

        enviadas, avisos = self.enviar(states, allowed=["prueba@ejemplo.com"])

        self.assertEqual(enviadas, 1)
        self.assertEqual([m["To"] for m in SmtpFalso.instancias[0].enviados], ["Prueba@Ejemplo.com"])
        self.assertIn("desconocido@ejemplo.com", avisos[0])
        registro = json.loads(self.registro.read_text())
        self.assertIn("skipped", registro["mail_2"])

    def test_omitido_no_se_responde_aunque_se_quite_la_lista(self):
        self.mail("mail_2", "¿Cuotas?", dict(META, **{"from": "desconocido@ejemplo.com"}))
        self.enviar({"mail_2": DERIVADA}, allowed=["prueba@ejemplo.com"])

        enviadas, _ = self.enviar({"mail_2": DERIVADA}, allowed=None)

        self.assertEqual(enviadas, 0)

    def test_lista_vacia_no_responde_a_nadie(self):
        self.mail("mail_1", "¿Costo?")

        enviadas, avisos = self.enviar({"mail_1": RESUELTA}, allowed=[])

        self.assertEqual(enviadas, 0)
        self.assertEqual(SmtpFalso.instancias, [])  # ni se conecta al servidor

if __name__ == "__main__":
    unittest.main()
