import tkinter as tk
from classe.sql import SQL 
from gui.ticket import Ticket
from tkinter import messagebox
from tkinter import simpledialog
from classe.parking import Parking
from tkinter import ttk
from gui.receipt import Receipt

class GUI:

    def __init__(self):
        self.app = tk.Tk()
        self.app.title("Gestion de parking")
        self.app.geometry("500x500")
        self.current_page = None
        self.sql =  SQL()
        self.parking = Parking()
        self.receipt = Receipt()
        self.ticket = Ticket()
        self.dataframe = self.ticket.toPandas()
        self.StatusPage()
        self.showPage(self.__status_frame)

    def start(self):
        self.app.mainloop()

    def showPage(self, page):

        if self.current_page is not None:
            self.current_page.pack_forget()
        if page == self.__status_frame:
            self.app.geometry("900x600")
            self.refreshTable()
            page.pack(fill="both", expand=True, padx=20, pady=20)
        else:
            self.app.geometry("500x500")
            page.pack(pady=30)

        self.current_page = page


    def refreshTable(self):
        self.dataframe = self.ticket.toPandas(self.__numero_recherche)
        self.afficherResultatRecherche()
        self.__status_label.config(
            text=f"Il reste {self.parking.verifCapacity()} places disponibles"
        )

        for widget in self.__table_frame.winfo_children():
            widget.destroy()

        colonnes = list(self.dataframe.columns)
        self.tableau = ttk.Treeview(
            self.__table_frame,
            columns=colonnes,
            show="headings"
        )
        self.tableau.bind("<<TreeviewSelect>>", self.onSelect)

        for colonne in colonnes:
            self.tableau.heading(colonne, text=colonne)
            self.tableau.column(colonne, anchor="center", width=150)

        for ligne in self.dataframe.itertuples(index=False, name=None):
            self.tableau.insert("", "end", values=ligne)

        self.tableau.pack(fill="both", expand=True)
    def backMenu(self):
        self.showPage(self.__frame)


    def quitApp(self):
        self.sql.CloseSql()
        self.app.quit()

    def StatusPage(self):
        self.__status_frame = tk.Frame(self.app)
        self.__title = tk.Label(self.__status_frame,text="Tableau de bord - Parking",font=("Arial", 18))
        self.__title.pack(pady=15)
        self.__status_label = tk.Label( self.__status_frame,text="",font=("Arial", 12, "bold"))
        self.__status_label.pack(pady=10)
        self.__actions_frame = tk.Frame(self.__status_frame)
        self.__actions_frame.pack(fill="x", padx=20, pady=10)
        tk.Button(self.__actions_frame,text="+ Nouvelle entrée",width=18,command=self.enter).pack(side="left", padx=5)
        tk.Button(self.__actions_frame,text="Enregistrer sortie",width=18,command=self.sortiSelection).pack(side="left", padx=5)
        tk.Button(self.__actions_frame,text="Payer ticket",width=18,command=self.payerSelection).pack(side="left", padx=5)
        tk.Button(self.__actions_frame,text="Supprimer ticket",width=18,command=self.supprimerSelection).pack(side="left", padx=5)        
        tk.Button(self.__actions_frame,text="Télécharger le reçu",width=18,command=self.telechargerRecu).pack(side="left", padx=5)
        tk.Button(self.__actions_frame,text="Actualiser",width=12,command=self.refreshTable).pack(side="left", padx=5)
        self.creerBarreRecherche()
        self.__table_frame = tk.Frame(self.__status_frame)
        self.__table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Button(self.__status_frame,text="Quitter",command=self.quitApp).pack(pady=10)

    def enter(self):
        plaque = simpledialog.askstring("Nouvelle entrée", "Plaque d'immatriculation :", parent=self.app)
        if plaque is None:
            return
        self.ticket.enter(plaque)
        self.effacerRecherche()

    def creerBarreRecherche(self) : 
        self.__numero_recherche = None 
        barre = tk.Frame(self.__status_frame) 
        barre.pack(fill='x', padx=20, pady=5)
        tk.Label(barre, text= "N° ticket / plaque :").pack(side="left",padx=5) 
        self.__recherche = tk.Entry(barre, width=20) 
        self.__recherche.pack(side="left", padx=5)
        self.__recherche.bind("<Return>", lambda event: self.rechercherTicket())
        tk.Button(barre, text="Rechercher", width=12, command=self.rechercherTicket).pack(side="left", padx=5)
        tk.Button(barre, text="Tout afficher", width=12, command=self.effacerRecherche).pack(side="left", padx=5)
        self.__resultat_recherche = tk.Label(barre, text="")
        self.__resultat_recherche.pack(side="left", padx=10)

    def rechercherTicket(self):
        saisie = self.__recherche.get()
        if not saisie.strip(): 
            self.effacerRecherche()
            return 
        texte = saisie.strip()
        if texte.isdigit():
            try:
                self.__numero_recherche = self.ticket.lireNumeroTicket(texte)
            except ValueError as erreur:
                messagebox.showerror("Recherche", str(erreur))
                return
        else:
            try:
                self.__numero_recherche = self.ticket.normaliserPlaque(texte)
            except ValueError as erreur:
                messagebox.showerror("Recherche", str(erreur))
                return
        self.refreshTable()

    def effacerRecherche(self): 
        self.__recherche.delete(0, tk.END) 
        self.__numero_recherche = None 
        self.refreshTable() 

    def afficherResultatRecherche(self) : 
        if self.__numero_recherche is None:
            texte = "" 
        elif self.dataframe.empty : 
            texte = f"aucun ticket trouvé pour {self.__numero_recherche}"
        else : 
            texte = f"ticket(s) trouvé(s) : {self.__numero_recherche}"
        self.__resultat_recherche.config(text=texte)


    def onSelect(self,event):
        selection = self.tableau.selection()
        if selection:
            item_id = selection[0]
            self.valeurs = self.tableau.item(item_id, "values")
            self.ticket_id_selectionne = int(self.valeurs[0])

    def sortiSelection(self):
        ticket_id = self.idTicketSelectionne()
        if ticket_id is not None:
            self.ticket.sortie(ticket_id)
            self.refreshTable()

    def payerSelection(self):
        ticket_id = self.idTicketSelectionne()
        if ticket_id is not None:
            montant = self.ticket.payer(ticket_id)
            if montant is not None:
                self._genererRecu(ticket_id)
                self.ticket.anonymiserPlaque(ticket_id)
            self.refreshTable()

    def supprimerSelection(self):
        ticket_id = self.idTicketSelectionne()
        if ticket_id is not None:
            self.ticket.supprimer(ticket_id)
            self.refreshTable()

    def telechargerRecu(self):
        ticket_id = self.idTicketSelectionne()
        if ticket_id is None:
            return
        self._genererRecu(ticket_id)

    def _genererRecu(self, ticket_id):
        donnees = self.ticket.obtenirDonneesRecu(ticket_id)
        if donnees is None:
            messagebox.showinfo(
                "Reçu indisponible",
                "Le reçu est disponible après la sortie et le paiement du ticket.",
            )
            return
        fichier = self.receipt.generate(**donnees)
        messagebox.showinfo("Reçu généré", f"Le reçu a été enregistré dans :\n{fichier}")

    def idTicketSelectionne(self):
        selection = self.tableau.selection()
        if not selection:
            messagebox.showinfo("Sélection requise", "Cliquez d'abord sur un ticket dans le tableau.")
            return None
        valeurs = self.tableau.item(selection[0], "values")
        return int(valeurs[0])



