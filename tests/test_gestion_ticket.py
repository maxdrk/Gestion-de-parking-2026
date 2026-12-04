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


    @patch("gui.ticket.messagebox.showinfo")
    def testEnterConserveLeTicketExistant(self, mock_showinfo):
        ticket = Ticket()
        premier_id = self.ajouterTicket()

        second_id = ticket.enter("2 def 456")

        self.assertIsNotNone(second_id)
        self.assertNotEqual(premier_id, second_id)

        lignes = self.sql.Command(
            "SELECT id, plaque FROM tickets ORDER BY id"
        ).fetchall()
        self.assertEqual(
            lignes,
            [(premier_id, "1-ABC-123"), (second_id, "2-DEF-456")],
        )


    @patch("gui.ticket.messagebox.showinfo")
    def testSortieModifieUniquementLeTicketConcerne(self, mock_showinfo):
        ticket = Ticket()
        ticket_id = self.ajouterTicket()
        autre_id = self.sql.Command(
            "INSERT INTO tickets (plaque) VALUES (?)",
            ("2-DEF-456",),
        ).lastrowid

        with patch("gui.ticket.datetime") as horloge:
            horloge.now.return_value = datetime(2026, 12, 4, 10, 0, 0)
            ticket.sortie(ticket_id)

        self.assertEqual(ticket.getId(ticket_id)[2], "2026-12-04 10:00:00")
        self.assertIsNone(ticket.getId(autre_id)[2])


    @patch("gui.ticket.messagebox.showinfo")
    @patch("gui.ticket.messagebox.askyesno", return_value=False)
    def testSupprimerConserveLeTicketSiAnnule(
        self, mock_askyesno, mock_showinfo
    ):
        ticket = Ticket()
        ticket_id = self.ajouterTicket()
        ligne_avant = ticket.getId(ticket_id)

        ticket.supprimer(ticket_id)

        mock_askyesno.assert_called_once()
        self.assertEqual(ticket.getId(ticket_id), ligne_avant)