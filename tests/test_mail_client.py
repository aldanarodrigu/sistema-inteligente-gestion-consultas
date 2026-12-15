# Pruebas del cliente IMAP con un servidor simulado (sin red).

import json
import tempfile
from pathlib import Path
import unittest
from datetime import date
from unittest.mock import patch

from consultas.adapters import mail_client


class ConexionFalsa:
    """Imita lo mínimo de imaplib.IMAP4_SSL y registra las búsquedas."""

    def __init__(self, uids=b""):
        self.uids = uids
        self.busquedas = []

    def uid(self, comando, *args):
        if comando == "search":
            self.busquedas.append(args)
            return "OK", [self.uids]
        raise AssertionError(f"Comando inesperado: {comando}")


class ImapDateTest(unittest.TestCase):
    def test_formato_con_mes_en_ingles(self):
        self.assertEqual(mail_client.imap_date(date(2026, 12, 14)), "14-Dec-2026")

    def test_dia_con_dos_digitos(self):
        self.assertEqual(mail_client.imap_date(date(2027, 1, 5)), "05-Jan-2027")


class ListUnreadUidsTest(unittest.TestCase):
    def test_sin_fecha_busca_solo_no_leidos(self):
        conexion = ConexionFalsa(b"3 7")

        uids = mail_client.list_unread_uids(conexion)

        self.assertEqual(uids, ["3", "7"])
        self.assertEqual(conexion.busquedas, [(None, "UNSEEN")])

    def test_con_fecha_agrega_since(self):
        conexion = ConexionFalsa(b"9")

        uids = mail_client.list_unread_uids(conexion, date(2026, 12, 14))

        self.assertEqual(uids, ["9"])
        self.assertEqual(conexion.busquedas, [(None, "UNSEEN", "SINCE", "14-Dec-2026")])

    def test_sin_resultados_devuelve_lista_vacia(self):
        conexion = ConexionFalsa(b"")

        self.assertEqual(mail_client.list_unread_uids(conexion, date(2026, 12, 14)), [])


class DownloadUnreadTest(unittest.TestCase):
    def test_pasa_la_fecha_a_la_busqueda(self):
        conexion = ConexionFalsa(b"")

        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(mail_client, "connect", return_value=conexion), \
                patch.object(mail_client, "_close"):
            guardados = mail_client.download_unread(
                "imap.example", "u", "p", tmp, since=date(2026, 12, 14)
            )

        self.assertEqual(guardados, [])
        self.assertEqual(conexion.busquedas, [(None, "UNSEEN", "SINCE", "14-Dec-2026")])


class ConexionConMails(ConexionFalsa):
    """Servidor simulado con mails para bajar."""

    def __init__(self, mails):
        super().__init__(" ".join(mails).encode())
        self.mails = mails
        self.leidos = []

    def uid(self, comando, *args):
        if comando == "fetch":
            return "OK", [(b"1", self.mails[args[0]])]
        if comando == "store":
            self.leidos.append(args[0])
            return "OK", []
        return super().uid(comando, *args)


class DescargaConMetadatosTest(unittest.TestCase):
    def test_guarda_metadatos_e_ignora_automaticos(self):
        normal = (b"From: Ana <ana@ejemplo.com>\nSubject: Duda\nMessage-ID: <m1@ej.com>\n"
                  b"Content-Type: text/plain; charset=utf-8\n\n\xc2\xbfTiene costo?")
        auto = (b"From: centro@gmail.com\nAuto-Submitted: auto-replied\nSubject: Re: Duda\n"
                b"Content-Type: text/plain; charset=utf-8\n\nRespuesta")
        conexion = ConexionConMails({"5": normal, "6": auto})

        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(mail_client, "connect", return_value=conexion), \
                patch.object(mail_client, "_close"):
            guardados = mail_client.download_unread("imap", "u", "p", tmp)
            archivos = sorted(p.name for p in Path(tmp).iterdir())
            meta = json.loads((Path(tmp) / "mail_5.json").read_text(encoding="utf-8"))

        self.assertEqual([p.name for p in guardados], ["mail_5.txt"])
        self.assertEqual(archivos, ["mail_5.json", "mail_5.txt"])
        self.assertEqual(meta["from"], "ana@ejemplo.com")
        self.assertEqual(meta["message_id"], "<m1@ej.com>")
        self.assertEqual(conexion.leidos, ["5", "6"])  # el automático se marca leído pero no se guarda


class RemitentesPermitidosTest(unittest.TestCase):
    def test_un_remitente_agrega_from_a_la_busqueda(self):
        conexion = ConexionFalsa(b"")

        mail_client.list_unread_uids(conexion, senders=["ana@ejemplo.com"])

        self.assertEqual(conexion.busquedas, [(None, "UNSEEN", "FROM", '"ana@ejemplo.com"')])

    def test_varios_remitentes_usan_or(self):
        conexion = ConexionFalsa(b"")

        mail_client.list_unread_uids(conexion, senders=["a@x.com", "b@x.com", "c@x.com"])

        self.assertEqual(
            conexion.busquedas,
            [(None, "UNSEEN", "OR", "FROM", '"a@x.com"', '(OR FROM "b@x.com" FROM "c@x.com")')],
        )

    def test_solo_baja_el_remitente_exacto_y_no_toca_los_demas(self):
        ana = (b"From: Ana <Ana@Ejemplo.com>\nSubject: Duda\n"
               b"Content-Type: text/plain; charset=utf-8\n\nHola")
        parecido = (b"From: otraana@ejemplo.com\nSubject: Otra\n"
                    b"Content-Type: text/plain; charset=utf-8\n\nHola")
        conexion = ConexionConMails({"5": ana, "6": parecido})

        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(mail_client, "connect", return_value=conexion), \
                patch.object(mail_client, "_close"):
            guardados = mail_client.download_unread("imap", "u", "p", tmp, senders=["ana@ejemplo.com"])

        self.assertEqual([p.name for p in guardados], ["mail_5.txt"])
        self.assertEqual(conexion.leidos, ["5"])  # el otro queda sin leer en el servidor
        self.assertEqual(conexion.busquedas, [(None, "UNSEEN", "FROM", '"ana@ejemplo.com"')])

    def test_lista_vacia_no_baja_nada_ni_se_conecta(self):
        with patch.object(mail_client, "connect") as connect:
            guardados = mail_client.download_unread("imap", "u", "p", "inbox", senders=[])

        self.assertEqual(guardados, [])
        connect.assert_not_called()

if __name__ == "__main__":
    unittest.main()
