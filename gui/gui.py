from datetime import datetime
import tkinter as tk

import pandas as pd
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
        self.app.geometry("1040x620")
        self.app.minsize(720, 440)
        self.current_page = None
        self.sql =  SQL()
        self.parking = Parking()
        self.receipt = Receipt()
        self.ticket = Ticket()
        self.StatusPage()
        self.showPage(self.__status_frame)

    def start(self):
        self.app.mainloop()

    def showPage(self, page):

        if self.current_page is not None:
            self.current_page.pack_forget()
        if page == self.__status_frame:
            self.refreshTable()
            page.pack(fill="both", expand=True, padx=20, pady=20)
        else:
            self.app.geometry("500x500")
            page.pack(pady=30)

        self.current_page = page


    def creerTableau(self):
        cadre = ttk.Frame(self.__status_frame)
        cadre.pack(fill="both", expand=True, pady=(8, 0))

        colonnes = {
            "Ticket": (76, "center"),
            "Plaque": (132, "w"),
            "Entrée": (157, "w"),
            "Sortie": (157, "w"),
            "Statut": (130, "w"),
            "Tarif": (100, "w"),
            "Montant payé": (115, "e"),
        }
        style = ttk.Style(self.app)
        style.configure("Tickets.Treeview", rowheight=30)
        style.configure("Tickets.Treeview.Heading", padding=(6, 6))

        self.tableau = ttk.Treeview(
            cadre, columns=list(colonnes), show="headings", selectmode="browse",
            style="Tickets.Treeview",
        )
        for titre, (largeur, alignement) in colonnes.items():
            self.tableau.heading(titre, text=titre, anchor=alignement)
            self.tableau.column(titre, width=largeur, minwidth=largeur, anchor=alignement)

        self.tableau.tag_configure("pair", background="white", foreground="gray")
        self.tableau.tag_configure("impair", background="white", foreground="gray")

        verticale = ttk.Scrollbar(cadre, orient="vertical", command=self.tableau.yview)
        horizontale = ttk.Scrollbar(cadre, orient="horizontal", command=self.tableau.xview)
        self.tableau.configure(yscrollcommand=verticale.set, xscrollcommand=horizontale.set)
        self.tableau.grid(row=0, column=0, sticky="nsew")
        verticale.grid(row=0, column=1, sticky="ns")
        horizontale.grid(row=1, column=0, sticky="ew")
        cadre.rowconfigure(0, weight=1)
        cadre.columnconfigure(0, weight=1)

    @staticmethod
    def formaterDate(valeur):
        if pd.isna(valeur) or valeur == "En cours":
            return "—"
        try:
            return datetime.fromisoformat(valeur).strftime("%d/%m/%Y %H:%M")
        except ValueError:
            return valeur

    def refreshTable(self):
        self.dataframe = self.ticket.toPandas(self.__numero_recherche)
        disponibles = self.parking.verifCapacity()
        self.__status_label.config(text=f"Places disponibles : {disponibles}")

        selection = self.tableau.selection()
        position = self.tableau.yview()[0]
        self.tableau.delete(*self.tableau.get_children())

        filtre = self.__filtre_statut.get()
        nombre = 0
        for ligne in self.dataframe.sort_values("Référence", ascending=False).itertuples(index=False, name=None):
            reference, plaque, entree, sortie, paiement, riverain, centimes = ligne
            if paiement == "Payé":
                statut = "Payé"
            elif sortie == "En cours":
                statut = "En cours"
            else:
                statut = "À payer"
            if filtre != "Tous les statuts" and statut != filtre:
                continue

            tarif = "—"
            if statut == "Payé" and (pd.notna(centimes) or riverain == 1):
                tarif = "Riverain" if riverain == 1 else "Standard"
            montant = "—" if pd.isna(centimes) else f"{centimes / 100:.2f} €".replace(".", ",")
            self.tableau.insert(
                "", "end", iid=str(reference),
                values=(reference, plaque, self.formaterDate(entree), self.formaterDate(sortie),
                        statut, tarif, montant),
                tags=("pair" if nombre % 2 == 0 else "impair",),
            )
            nombre += 1

        if selection and self.tableau.exists(selection[0]):
            self.tableau.selection_set(selection[0])
            self.tableau.focus(selection[0])
            self.tableau.yview_moveto(position)

        texte = f"{nombre} ticket{'s' if nombre > 1 else ''} affiché{'s' if nombre > 1 else ''}"
        self.__resultat_recherche.config(text=texte if nombre else "Aucun ticket à afficher")

    def backMenu(self):
        self.showPage(self.__frame)


    def quitApp(self):
        self.sql.CloseSql()
        self.app.quit()

    def StatusPage(self):
        self.__status_frame = ttk.Frame(self.app)
        entete = ttk.Frame(self.__status_frame)
        entete.pack(fill="x", pady=(0, 16))
        ttk.Label(entete, text="Tickets du Parking Valmont", font=("TkDefaultFont", 20, "bold")).pack(side="left")
        self.__status_label = ttk.Label(entete)
        self.__status_label.pack(side="right")

        actions = ttk.Frame(self.__status_frame)
        actions.pack(fill="x", pady=(0, 12))
        for texte, commande in (
            ("Nouvelle entrée", self.enter),
            ("Enregistrer la sortie", self.sortiSelection),
            ("Payer", self.payerSelection),
            ("Supprimer", self.supprimerSelection),
            ("Actualiser", self.refreshTable),
        ):
            ttk.Button(actions, text=texte, command=commande).pack(side="left", padx=(0, 6))

        self.creerBarreRecherche()
        self.creerTableau()

        pied = ttk.Frame(self.__status_frame)
        pied.pack(fill="x", pady=(10, 0))
        self.__resultat_recherche = ttk.Label(pied)
        self.__resultat_recherche.pack(side="left")
        ttk.Button(pied, text="Quitter", command=self.quitApp).pack(side="right")

    def enter(self):
        plaque = simpledialog.askstring("Nouvelle entrée", "Plaque d'immatriculation :", parent=self.app)
        if plaque is None:
            return
        self.ticket.enter(plaque)
        self.effacerRecherche()

    def creerBarreRecherche(self):
        self.__numero_recherche = None
        barre = ttk.Frame(self.__status_frame)
        barre.pack(fill="x")
        ttk.Label(barre, text="N° ticket ou plaque").pack(side="left", padx=(0, 6))
        self.__recherche = ttk.Entry(barre, width=17)
        self.__recherche.pack(side="left", padx=(0, 6))
        self.__recherche.bind("<Return>", lambda event: self.rechercherTicket())
        ttk.Button(barre, text="Rechercher", command=self.rechercherTicket).pack(side="left", padx=(0, 4))
        ttk.Button(barre, text="Effacer", command=self.effacerRecherche).pack(side="left")
        self.__filtre_statut = ttk.Combobox(
            barre, state="readonly", width=16,
            values=("Tous les statuts", "En cours", "À payer", "Payé"),
        )
        self.__filtre_statut.current(0)
        self.__filtre_statut.pack(side="right")
        self.__filtre_statut.bind("<<ComboboxSelected>>", lambda event: self.refreshTable())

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
        return int(selection[0])



