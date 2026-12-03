import os
import sqlite3
import tempfile
import unittest

from classe.sql import SQL


class TestSQL(unittest.TestCase):
    def setUp(self):
        dossierInitial = os.getcwd()
        dossierTest = tempfile.TemporaryDirectory()
        self.addCleanup(dossierTest.cleanup)
        self.addCleanup(os.chdir, dossierInitial)
        os.chdir(dossierTest.name)
        self.sql = SQL()
        self.connexionFermee = False
        self.addCleanup(self.fermerConnexion)

    def fermerConnexion(self):
        if not self.connexionFermee:
            self.sql.CloseSql()

    def testCreationDeLaTable(self):
        curseur = self.sql.Command(
            "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "tickets"),
        )
        self.assertEqual(curseur.fetchone(), ("tickets",))

    def testVerifSqlConserveLesTickets(self):
        self.sql.Command("INSERT INTO tickets DEFAULT VALUES")
        self.sql.verifSql()

        curseur = self.sql.Command("SELECT COUNT(*) FROM tickets")
        self.assertEqual(curseur.fetchone(), (1,))

    def testInsertionValeursParDefautEtCommit(self):
        curseur = self.sql.Command("INSERT INTO tickets DEFAULT VALUES")
        ticketId = curseur.lastrowid

        autreConnexion = sqlite3.connect("tickets.db")
        self.addCleanup(autreConnexion.close)

        ticket = autreConnexion.execute(
            """
            SELECT heure_entree, heure_sortie, paid_ticket
            FROM tickets WHERE id = ?
            """,
            (ticketId,),
        ).fetchone()

        self.assertIsNotNone(ticket)
        heureEntree, heureSortie, paiement = ticket
        self.assertTrue(heureEntree)
        self.assertIsNone(heureSortie)
        self.assertEqual(paiement, 0)

    def testModificationEtSuppression(self):
        ticketId = self.sql.Command(
            "INSERT INTO tickets DEFAULT VALUES"
        ).lastrowid

        self.sql.Command(
            "UPDATE tickets SET paid_ticket = ? WHERE id = ?",
            (True, ticketId),
        )
        curseur = self.sql.Command(
            "SELECT paid_ticket FROM tickets WHERE id = ?", (ticketId,)
        )
        self.assertEqual(curseur.fetchone(), (1,))

        self.sql.Command("DELETE FROM tickets WHERE id = ?", (ticketId,))
        curseur = self.sql.Command(
            "SELECT id FROM tickets WHERE id = ?", (ticketId,)
        )
        self.assertIsNone(curseur.fetchone())

    def testRequeteInvalideRenvoieUneErreur(self):
        resultat = self.sql.Command("SELECT * FROM table_inexistante")
        self.assertIsInstance(resultat, sqlite3.OperationalError)

    def testFermetureDeLaConnexion(self):
        self.sql.CloseSql()
        self.connexionFermee = True

        resultat = self.sql.Command("SELECT 1")
        self.assertIsInstance(resultat, sqlite3.ProgrammingError)


if __name__ == "__main__":
    unittest.main(verbosity=2)
