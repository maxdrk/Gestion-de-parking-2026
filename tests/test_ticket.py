import unittest 
from datetime import datetime, timedelta 

from gui.ticket import Ticket 

#date fixe (un mercredi) : le test ne depend jamais de l'heure reelle 
ENTREE = datetime(2026,12,2,8,0) 

def sortieApres(minutes : int) -> datetime: 
    return ENTREE + timedelta(minutes=minutes) 

class TestCalculerTarif(unittest.TestCase): 

    def test10MinutesGratuit(self):
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(10)), 0.0, places=2)

    def test30MinutesGratuit(self) : 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(30)), 0.0, places=2)

    def test31MinutesUnQuartDHeure(self):
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(31)), 0.30, places=2)

    def test45MinutesUnQuartDHeure(self) : 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(45)), 0.30, places=2)

    def test46MinutesDeuxQuartsDHeure(self):
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(46)), 0.60, places=2)

    def testDeuxHeures(self) : 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(120)), 1.80, places=2)

    def testJusteSousLePlafond(self) : 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(615)), 11.70, places=2)

    def testPlafondAtteint(self): 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(630)), 12.00, places=2)

    def testPlafondDepasse(self): 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(24 * 60)), 12.00, places=2)

    def testSortieAvantEntreeGratuit(self) : 
        self.assertAlmostEqual(Ticket.calculerTarif(ENTREE, sortieApres(-5)), 0.0, places=2)

class TestNormaliserPlaque(unittest.TestCase) : 

    def testPlaqueDejaNormalisee(self):
        self.assertEqual(Ticket.normaliserPlaque("1-ABC-123"), "1-ABC-123")

    def testPlaqueSansTiretsMinuscules(self):
        self.assertEqual(Ticket.normaliserPlaque("1abc123"), "1-ABC-123")

    def testPlaqueAvecEspaces(self):
        self.assertEqual(Ticket.normaliserPlaque(" 2 abc 123 "), "2-ABC-123")

    def testPremierChiffre0Refuse(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("0-ABC-123")

    def testPremierChiffre3Refuse(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("3-ABC-123")

    def testDeuxLettresRefuse(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("1-AB-123")

    def testQuatreLettresRefuse(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("1-ABCD-123")

    def testDeuxChiffresRefuse(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("1-ABC-12")

    def testPlaqueFrancaiseRefusee(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("AB-123-CD")

    def testPlaqueVideRefusee(self):
        with self.assertRaises(ValueError):
            Ticket.normaliserPlaque("")


class TestLireNumeroTicket(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # lireNumeroTicket a besoin d'un objet Ticket (elle prend self).
        cls.ticket = Ticket()

    def testNumeroValide(self):
        self.assertEqual(self.ticket.lireNumeroTicket("12"), 12)

    def testEspacesIgnores(self):
        self.assertEqual(self.ticket.lireNumeroTicket(" 7 "), 7)

    def testPremierTicket(self):
        self.assertEqual(self.ticket.lireNumeroTicket("1"), 1)

    def testZeroRefuse(self):
        with self.assertRaises(ValueError):
            self.ticket.lireNumeroTicket("0")

    def testSaisieVideRefusee(self):
        with self.assertRaises(ValueError):
            self.ticket.lireNumeroTicket("")

    def testLettresRefusees(self):
        with self.assertRaises(ValueError):
            self.ticket.lireNumeroTicket("abc")

    def testNegatifRefuse(self):
        with self.assertRaises(ValueError):
            self.ticket.lireNumeroTicket("-3")

    def testDecimalRefuse(self):
        with self.assertRaises(ValueError):
            self.ticket.lireNumeroTicket("1.5")


if __name__ == "__main__":
    unittest.main()
