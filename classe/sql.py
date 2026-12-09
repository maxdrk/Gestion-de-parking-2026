import sqlite3

class SQL:

    def __init__(self):
        self.__connection = sqlite3.connect("tickets.db")
        try:
            self.verifSql()
        except sqlite3.Error:
            self.__connection.close()
            raise

    def verifSql(self):
        initialiser_tickets(self.__connection)

    def CloseSql(self):
        self.__connection.close()
    def Command(self, command: str, params=()):
        try:
            cursor = self.__connection.execute(command, params)
            self.__connection.commit()
            return cursor
        except sqlite3.Error as e:
            return e


def ouvrir_base():
    connexion = sqlite3.connect("tickets.db")
    try:
        initialiser_tickets(connexion)
    except sqlite3.Error:
        connexion.close()
        raise
    return connexion


def initialiser_tickets(connexion):
    with connexion:
        connexion.execute("BEGIN IMMEDIATE")
        connexion.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                heure_entree TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                heure_sortie TEXT,
                paid_ticket BOOLEAN DEFAULT FALSE,
                plaque TEXT,
                riverain BOOLEAN DEFAULT 0,
                montant_centimes INTEGER CHECK (montant_centimes >= 0)
            )
        """)
        colonnes = {
            ligne[1] for ligne in connexion.execute("PRAGMA table_info(tickets)")
        }
        if "paid_ticket" not in colonnes:
            connexion.execute("ALTER TABLE tickets ADD COLUMN paid_ticket BOOLEAN DEFAULT FALSE")
            if "paid_tickets" in colonnes:
                connexion.execute("UPDATE tickets SET paid_ticket = COALESCE(paid_tickets, 0)")
        if "plaque" not in colonnes:
            connexion.execute("ALTER TABLE tickets ADD COLUMN plaque TEXT")
        if "riverain" not in colonnes:
            connexion.execute("ALTER TABLE tickets ADD COLUMN riverain BOOLEAN DEFAULT 0")
        if "montant_centimes" not in colonnes:
            connexion.execute("""
                ALTER TABLE tickets ADD COLUMN montant_centimes INTEGER CHECK (montant_centimes >= 0)
            """)
