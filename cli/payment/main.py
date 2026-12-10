from classe.sql import ouvrir_base
import cli.payment.getTicket as getTicket

def initSql():
    return ouvrir_base()

def init():
    connexion = initSql()
    try:
        while True:
            ticket_id = int(input("Introduire le numéro du ticket :"))
            getTicket.getTickets(connexion=connexion, id=ticket_id)
            back = str(input("Revenir au menu ? Y/N :")).lower()
            if back == "y":
                break
    finally:
        connexion.close()
