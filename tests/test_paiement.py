import gc
import os
import tempfile
import unittest
import warnings
from datetime import datetime
from unittest.mock import patch

from classe.sql import SQL
from classe.parking import Parking
from gui.ticket import Ticket


ENTREE = "2026-12-02 08:00:00"


class BaseTemporaire(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)
        self.dossierInitial = os.getcwd()
        self.dossier = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        os.chdir(self.dossier.name)
        self.sql = SQL() 

    def tearDown(self):
        gc.collect() 
        self.sql.CloseSql()
        os.chdir(self.dossierInitial)
        self.dossier.cleanup()

    def ajouterTicket(self, sortie=None, paye=0, entree=ENTREE, plaque="1-ABC-123") -> int:
        cursor = self.sql.Command(
            "INSERT INTO tickets (plaque, heure_entree, heure_sortie, paid_ticket) VALUES (?, ?, ?, ?)",
            (plaque, entree, sortie, paye),
        )
        return cursor.lastrowid

    def estPaye(self, ticketId) -> int:
        return self.sql.Command(
            "SELECT paid_ticket FROM tickets WHERE id = ?", (ticketId,)
        ).fetchone()[0]


class TestPayer(BaseTemporaire):

    def setUp(self):
        super().setUp()
        self.ticket = Ticket()

    def payer(self, ticketId, confirmation=True, saisie=None):
        with patch("gui.ticket.messagebox.askyesno", side_effect=[False, confirmation]), \
             patch("gui.ticket.messagebox.showinfo"), \
             patch("gui.ticket.messagebox.showerror"), \
             patch("gui.ticket.simpledialog.askinteger", return_value=saisie):
            return self.ticket.payer(ticketId)

    def testSaisieAnnulee(self):
        self.assertIsNone(self.payer(None, saisie=None))

    def testNumeroSaisiDansLaFenetre(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00")
        self.assertAlmostEqual(self.payer(None, saisie=ticketId), 1.80, places=2)
        self.assertEqual(self.estPaye(ticketId), 1)

    def testTicketInexistant(self):
        self.assertIsNone(self.payer(99))

    def testTicketToujoursOuvert(self):
        ticketId = self.ajouterTicket(sortie=None)
        self.assertIsNone(self.payer(ticketId))
        self.assertEqual(self.estPaye(ticketId), 0)

    def testTicketDejaPaye(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00", paye=1)
        self.assertIsNone(self.payer(ticketId))

    def testPaiementConfirmeDeuxHeures(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00")
        self.assertAlmostEqual(self.payer(ticketId, confirmation=True), 1.80, places=2)
        self.assertEqual(self.estPaye(ticketId), 1)

    def testPaiementAnnule(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00")
        self.assertIsNone(self.payer(ticketId, confirmation=False))
        self.assertEqual(self.estPaye(ticketId), 0)

    def test30MinutesGratuit(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 08:30:00")
        self.assertAlmostEqual(self.payer(ticketId), 0.0, places=2)
        self.assertEqual(self.estPaye(ticketId), 1)

    def testPlafondAtteint(self):
        ticketId = self.ajouterTicket(sortie="2026-12-03 08:00:00")
        self.assertAlmostEqual(self.payer(ticketId), 12.00, places=2)


class TestObtenirDonneesRecu(BaseTemporaire):

    def setUp(self):
        super().setUp()
        self.ticket = Ticket()

    def testTicketInexistant(self):
        self.assertIsNone(self.ticket.obtenirDonneesRecu(99))

    def testTicketToujoursOuvert(self):
        ticketId = self.ajouterTicket(sortie=None)
        self.assertIsNone(self.ticket.obtenirDonneesRecu(ticketId))

    def testTicketSortiNonPaye(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00", paye=0)
        self.assertIsNone(self.ticket.obtenirDonneesRecu(ticketId))

    def testTicketPayeDeuxHeures(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00", paye=1)
        donnees = self.ticket.obtenirDonneesRecu(ticketId)
        self.assertEqual(donnees["ticket_id"], ticketId)
        self.assertEqual(donnees["plaque"], "1-ABC-123")
        self.assertEqual(donnees["entree"], datetime(2026, 12, 2, 8, 0))
        self.assertEqual(donnees["sortie"], datetime(2026, 12, 2, 10, 0))
        self.assertAlmostEqual(donnees["total"], 1.80, places=2)

    def testPlaqueAbsente(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00", paye=1, plaque=None)
        self.assertIsNone(self.ticket.obtenirDonneesRecu(ticketId)["plaque"])

    def test30MinutesGratuit(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 08:30:00", paye=1)
        self.assertAlmostEqual(self.ticket.obtenirDonneesRecu(ticketId)["total"], 0.0, places=2)

    def testPlafondAtteint(self):
        ticketId = self.ajouterTicket(sortie="2026-12-03 08:00:00", paye=1)
        self.assertAlmostEqual(self.ticket.obtenirDonneesRecu(ticketId)["total"], 12.00, places=2)

    def testNeModifiePasLaBase(self):
        ticketId = self.ajouterTicket(sortie="2026-12-02 10:00:00", paye=0)
        self.ticket.obtenirDonneesRecu(ticketId)
        self.assertEqual(self.estPaye(ticketId), 0)


class TestVerifCapacity(BaseTemporaire):

    def testParkingVide(self):
        self.assertEqual(Parking().verifCapacity(), 220)

    def testSeulsLesVehiculesPresentsComptent(self):
        for _ in range(3):
            self.ajouterTicket(sortie=None)
        for _ in range(2):
            self.ajouterTicket(sortie="2026-12-02 10:00:00")
        self.assertEqual(Parking().verifCapacity(), 217)

    def testParkingComplet(self):
        for _ in range(220):
            self.ajouterTicket(sortie=None)
        self.assertEqual(Parking().verifCapacity(), 0)

    def testSurcapaciteNegatif(self):
        for _ in range(221):
            self.ajouterTicket(sortie=None)
        self.assertEqual(Parking().verifCapacity(), -1)

    def testCapacitePersonnalisee(self):
        for _ in range(3):
            self.ajouterTicket(sortie=None)
        self.assertEqual(Parking(capacity=5).verifCapacity(), 2)

    def testErreurBaseRenvoieFalse(self):
        parking = Parking()
        self.sql.Command("DROP TABLE tickets")
        self.assertIs(parking.verifCapacity(), False)


if __name__ == "__main__":
    unittest.main()
