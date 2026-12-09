# Gestion de parking 2026

Application Python de gestion d’un parking. Elle permet de créer des tickets d’entrée, d’enregistrer les sorties, de calculer et confirmer les paiements, et de consulter les tickets. Les données sont stockées dans une base SQLite (`tickets.db`), créée au lancement.

Présentation du projet : [wiki](https://github.com/maxdrk/Gestion-de-parking-2026/wiki).


## Lancer l’application

### Depuis les sources

Les commandes s’exécutent depuis la racine du projet. Les scripts `run_env` créent un environnement virtuel, installent les dépendances et démarrent la version console.

Windows PowerShell :

```powershell
.\run_env.ps1
```

Linux / macOS :

```bash
bash run_env.sh
```

Si Python et les dépendances sont déjà installés, lancer directement l’interface voulue :

```bash
python main_cli.py   # Console
python main_gui.py   # Interface graphique Tkinter
python main_tui.py   # Interface terminal Textual
```

### Exécutable Windows

Un exécutable Windows est disponible dans `output/valmont.exe`. Il peut être démarré directement depuis l’Explorateur de fichiers. La base `tickets.db` est créée dans le dossier de travail au premier lancement.

L’interface graphique enregistre les reçus PDF dans `Documents/Parking Valmont/receipts`. Ce dossier est créé au premier reçu. Sous Windows, l’application utilise l’emplacement configuré pour Documents, y compris si ce dossier est redirigé vers OneDrive.

## Tests unitaires

Depuis la racine du projet, avec l’environnement virtuel activé, lancer toute la suite ou un seul module :

```bash
python -m unittest
python -m unittest tests.test_ticket
```

## Fonctionnalités

- **Console (`main_cli.py`)** : entrée, sortie et paiement d’un ticket.
- **Interface graphique (`main_gui.py`)** : tableau des tickets, recherche par numéro ou plaque, entrée avec plaque belge, enregistrement d’une sortie et paiement.
- **Interface terminal (`main_tui.py`)** : gestion des tickets et paiements dans un terminal.
- **Capacité** : 220 places par défaut.
- **Tarification** : 30 minutes gratuites, puis 0,30 € par quart d’heure commencé, avec un maximum de 12 €.

Le format de plaque belge accepté par l’interface graphique est `1-ABC-123` ou `2-ABC-123`. Les espaces et tirets peuvent être omis lors de la saisie ; la plaque est enregistrée avec les tirets.

## Arborescence

```text
├── main_cli.py              # Point d’entrée console
├── main_gui.py              # Point d’entrée interface graphique
├── main_tui.py              # Point d’entrée interface terminal
├── requirements.txt         # Dépendances Python
├── run_env.ps1              # Installation et lancement sous Windows
├── run_env.sh               # Installation et lancement sous Linux/macOS
├── output/
│   └── valmont.exe           # Exécutable Windows
├── classe/
│   ├── sql.py                # Connexion et initialisation SQLite
│   └── parking.py            # Vérification de la capacité
├── cli/
│   ├── tickets/              # Entrées, sorties et affichage des tickets
│   └── payment/              # Paiement
├── gui/
│   ├── gui.py                # Fenêtres et interactions graphiques
│   ├── ticket.py             # Logique des tickets de l’interface graphique
│   ├── parking.py
│   └── sql.py
├── tui/
│   ├── tui.py                # Interface terminal
│   ├── main_tui.py
│   └── tui.tcss              # Styles Textual
├── src/
│   └── requirement.txt
└── docs/                     # Cahier des charges et diagrammes
```

## Dépendances

Les dépendances Python sont listées dans `requirements.txt` : `pandas`, `pandastable` et `textual`.

## Documentation

- [Wiki du projet](https://github.com/maxdrk/Gestion-de-parking-2026/wiki)
- Cahier des charges : `docs/Cahier des charges/cdc.md`
- Diagrammes : `docs/Diagrammes/`
- Cas d’utilisation : `docs/Use Case/`

---

© Maxime Derick, Gregory Kabasele, Liam Bruyère et Vladyslav Volodichev
