from classe.parking import Parking
from classe.sql import SQL
from tkinter import messagebox
from datetime import datetime, timedelta
from tkinter import simpledialog
import json
import pandas as pd
from io import StringIO
import math
import re

class Ticket:

    def __init__(self):
        self.__parking = Parking()
        self.__sql = SQL()
        self.nettoyageRGPD()
        self.toPandas()


    def lireNumeroTicket(self ,saisie : str) -> int : 
        texte = saisie.strip()
        est_numero_valide = texte.isdigit() and int(texte) > 0 
        if not est_numero_valide :
            raise ValueError("le numéro de ticket doit être un nombre entier positif.")
        return int(texte)     

    @staticmethod
    def normaliserPlaque(saisie: str) -> str:
        compacte = re.sub(r"[\s-]", "", saisie).upper()
        if not re.fullmatch(r"[12][A-Z]{3}\d{3}", compacte):
            raise ValueError("Format belge attendu : 1-ABC-123 (ex. 2-ABC-123).")
        return f"{compacte[0]}-{compacte[1:4]}-{compacte[4:]}"

    def enter(self, plaque: str):
        try:
            plaque = self.normaliserPlaque(plaque)
        except ValueError as erreur:
            messagebox.showerror("Plaque invalide", str(erreur))
            return None
        if self.__parking.verifCapacity():
            command = self.__sql.Command(
                "INSERT INTO tickets (plaque) VALUES (?)", (plaque,)
            )
            if isinstance(command, Exception):
                messagebox.showerror("Erreur",f"Erreur lors de la génération du ticket : {command}")
                return None
            ticketId = command.lastrowid
            messagebox.showinfo("succès",f"Ticket généré avec succès \n numéro : {ticketId}")
            return ticketId
        else:
            messagebox.showerror("Erreur","Parking complet")
            return None
    def sortie(self,ticketId):
        #ticketId = simpledialog.askinteger(title="Numéro du ticket",prompt="Quel est le numéro du ticket à clôturer ?")
        if ticketId is None:
            return
        ticket = self.ObtenirTicket(ticketId)
        if ticket is None:
            return
        heure_sortie = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = self.__sql.Command("UPDATE tickets SET heure_sortie = ? WHERE id = ?",(heure_sortie, ticketId))
        if isinstance(result, Exception): 
            messagebox.showerror("Erreur",f"Impossible de clôturer le ticket : {result}")
            return
        if result.rowcount == 0:
            messagebox.showerror( "Erreur","Aucun ticket n'a été modifié.")
            return
        messagebox.showinfo("Succès",f"Ticket {ticketId} clôturé avec succès !\n"f"Heure de sortie : {heure_sortie}")

    def getId(self, ticketId):
        return self.__sql.Command("SELECT id, heure_entree, heure_sortie FROM tickets WHERE id = ?",(ticketId,)).fetchone()

    @staticmethod
    def minutesHorsDimanche(entree, sortie):
        minutes = 0
        moment = entree
        while moment < sortie:
            if moment.weekday() != 6:   
                minutes += 1
            moment += timedelta(minutes=1)
        return minutes

    @staticmethod
    def calculerTarif(entree, sortie, riverain=False):
        duree_minutes = Ticket.minutesHorsDimanche(entree, sortie)
        minutes_facturables = max(0, duree_minutes - 30)
        tranches = math.ceil(minutes_facturables / 15)
        total = min(tranches * 0.30, 12)
        if riverain:
            total = total * 0.5
        return round(total, 2)

    def obtenirDonneesRecu(self, ticketId):
        ligne = self.__sql.Command(
            "SELECT plaque,heure_entree, heure_sortie, paid_ticket, riverain, montant_centimes FROM tickets WHERE id = ?",
            (ticketId,),
        ).fetchone()
        if ligne is None:
            return None
        plaque, heure_entree, heure_sortie, paye, riverain, montant_centimes = ligne
        if heure_sortie is None or not paye:
            return None
        entree = datetime.fromisoformat(heure_entree)
        sortie = datetime.fromisoformat(heure_sortie)
        return {
            "plaque" : plaque,
            "ticket_id": ticketId,
            "entree": entree,
            "sortie": sortie,
            "total": (
                montant_centimes / 100 if montant_centimes is not None
                else self.calculerTarif(entree, sortie, bool(riverain))
            ),
            "riverain": bool(riverain),
        }

    def ObtenirTicket(self, ticketId):
        ticket = self.getId(ticketId)
        if ticket is None:
            messagebox.showerror("Erreur","Aucun ticket trouvé pour cet ID.")
            return None

        if ticket[2] is not None:
            messagebox.showinfo("Info","Ce ticket a déjà été clôturé.")
            return None

        return ticket

    def payer(self, ticketId=None):
        if ticketId is None:
            ticketId = simpledialog.askinteger(title="Numéro du ticket", prompt="Quel est le numéro du ticket à payer ?")
        if ticketId is None:
            return None

        ticket = self.__sql.Command("""SELECT heure_entree, heure_sortie, paid_ticket FROM tickets WHERE id = ?""", (ticketId,)).fetchone()
        if ticket is None:
            messagebox.showerror("Erreur", "Aucun ticket existant pour cette référence.")
            return None
            
        heure_entree, heure_sortie, paid_ticket = ticket
        if heure_sortie is None:
            messagebox.showinfo("Info", "Ce ticket est toujours ouvert (véhicule non sorti).")
            return None
            
        if paid_ticket == 1:
            messagebox.showinfo("Info", "Le ticket est déjà payé.")
            return None
            
        entree = datetime.fromisoformat(heure_entree)
        sortie = datetime.fromisoformat(heure_sortie)
        duree = sortie - entree
        messagebox.showinfo("Info", f"Durée du stationnement : {duree}")
        riverain = messagebox.askyesno("Carte riverain", "Le client présente-t-il une carte riverain ?")
        total = self.calculerTarif(entree, sortie, riverain)
        reduction = "\n(réduction riverain -50 % appliquée)" if riverain else ""
    
        pay = messagebox.askyesno("Confirmation", f"Montant à payer : {total:.2f} €{reduction}\nConfirmer le paiement ?")
        if pay:
            resultat = self.__sql.Command(
                """UPDATE tickets SET paid_ticket = 1, riverain = ?, montant_centimes = ?
                   WHERE id = ? AND COALESCE(paid_ticket, 0) = 0""",
                (int(riverain), round(total * 100), ticketId),
            )
            if isinstance(resultat, Exception):
                messagebox.showerror("Erreur", f"Impossible d’enregistrer le paiement : {resultat}")
                return None
            if resultat.rowcount == 0:
                messagebox.showinfo("Info", "Paiement déjà enregistré ou ticket introuvable.")
                return None
            messagebox.showinfo("Succès", "Paiement enregistré !")
            return total
        return None
    
    def supprimer(self, ticketId):
        if not messagebox.askyesno("Confirmation", f"Supprimer définitivement le ticket {ticketId} ?"):
            return
        result = self.__sql.Command("DELETE FROM tickets WHERE id = ?", (ticketId,))
        if isinstance(result, Exception):
            messagebox.showerror("Erreur", f"Impossible de supprimer le ticket : {result}")
            return
        if result.rowcount == 0:
            messagebox.showerror("Erreur", "Aucun ticket trouvé pour cet ID.")
            return
        messagebox.showinfo("Succès", f"Ticket {ticketId} supprimé.")

    def nettoyageRGPD(self):
        self.__sql.Command("DELETE FROM tickets WHERE heure_sortie IS NOT NULL AND heure_sortie < datetime('now', 'localtime', '-2 years')")
        self.__sql.Command("UPDATE tickets SET plaque = NULL WHERE heure_sortie IS NOT NULL AND paid_ticket = 1 AND plaque IS NOT NULL")

    def anonymiserPlaque(self, ticketId):
        self.__sql.Command("UPDATE tickets SET plaque = NULL WHERE id = ?", (ticketId,))

    def FormatJson(self):
        cursor = self.__sql.Command("SELECT id as référence, plaque, heure_entree as arrivée, heure_sortie as sortie FROM tickets")
        colonnes = [description[0] for description in cursor.description]
        lignes = cursor.fetchall()
        data = [dict(zip(colonnes, ligne)) for ligne in lignes]
        return json.dumps(data, ensure_ascii=False, indent=4)

    def toPandas(self, recherche: int | str | None = None) -> pd.DataFrame:
        requete = 'SELECT id AS "Référence", plaque AS "Plaque", heure_entree AS "Entrée", heure_sortie AS "Sortie", paid_ticket AS "Paiement",riverain,montant_centimes as "montant" FROM tickets'
        parametres = () 
        if recherche is not None:
            if isinstance(recherche, int):
                requete += " WHERE id = ?"
            else:
                requete += " WHERE UPPER(REPLACE(REPLACE(plaque, ' ', ''), '-', '')) = ?"
                recherche = recherche.replace("-", "")
            parametres = (recherche,)
        cursor = self.__sql.Command(requete, parametres) 

        colonnes = [description[0] for description in cursor.description]
        lignes = cursor.fetchall()
        self.dataframe = pd.DataFrame(lignes, columns=colonnes)

        if not self.dataframe.empty:
            col_id = self.dataframe.columns[0]
            self.dataframe[col_id] = pd.to_numeric(
                self.dataframe[col_id], errors="coerce"
            ).astype("Int64")

            col_plaque = self.dataframe.columns[1]
            self.dataframe[col_plaque] = self.dataframe[col_plaque].fillna("Anonymisée")
            col_sortie = self.dataframe.columns[3]
            self.dataframe[col_sortie] = self.dataframe[col_sortie].fillna("En cours")

            col_paye = self.dataframe.columns[4]

            valeurs = pd.to_numeric(self.dataframe[col_paye], errors="coerce")
            self.dataframe[col_paye] = valeurs.map({
                1: "Payé",
                0: "Pas payé",
            })

        return self.dataframe

