import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch

from classe.sql import SQL
from gui.ticket import Ticket


class TestGestionTicket(unittest.TestCase):
    def setUp(self):
        dossierInitial = os.getcwd()
        dossierTest = tempfile.TemporaryDirectory()
        self.addCleanup(dossierTest.cleanup)

        os.chdir(dossierTest.name)
        self.addCleanup(os.chdir, dossierInitial)

        self.sql = SQL()
        self.addCleanup(self.sql.CloseSql)

    def ajouterTicket(self):
        curseur = self.sql.Command(
            "INSERT INTO tickets (plaque) VALUES (?)",
            ("1-ABC-123",),
        )
        return curseur.lastrowid

    @patch("gui.ticket.messagebox.showinfo")
    def testEnterCreeUnTicketAvecPlaqueNormalisee(self, mock_showinfo):
        ticket = Ticket()

        ticket_id = ticket.enter("1 abc 123")

        self.assertIsNotNone(ticket_id)
        ligne = self.sql.Command(
            "SELECT plaque FROM tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()
        self.assertEqual(ligne, ("1-ABC-123",))

    @patch("gui.ticket.messagebox.showinfo")
    def testSortieEnregistreHeureDeSortie(self, mock_showinfo):
        ticket = Ticket()
        ticket_id = self.ajouterTicket()
        self.assertIsNone(ticket.getId(ticket_id)[2])

        with patch("gui.ticket.datetime") as horloge:
            horloge.now.return_value = datetime(2026, 12, 4, 10, 0, 0)
            ticket.sortie(ticket_id)

        self.assertEqual(ticket.getId(ticket_id)[2], "2026-12-04 10:00:00")

    @patch("gui.ticket.messagebox.showinfo")
    @patch("gui.ticket.messagebox.askyesno", return_value=True)
    def testSupprimerEffaceLeTicketApresConfirmation(
        self, mock_askyesno, mock_showinfo
    ):
        ticket = Ticket()
        ticket_id = self.ajouterTicket()
        self.assertIsNotNone(ticket.getId(ticket_id))

        ticket.supprimer(ticket_id)

        mock_askyesno.assert_called_once()
        self.assertIsNone(ticket.getId(ticket_id))