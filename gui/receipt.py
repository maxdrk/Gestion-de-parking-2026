from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from pathlib import Path
import sys


def _dossier_documents():
    if sys.platform == "win32":
        from ctypes import create_unicode_buffer, windll

        csidl_personal = 0x0005
        chemin = create_unicode_buffer(260)
        if windll.shell32.SHGetFolderPathW(None, csidl_personal, None, 0, chemin) == 0:
            return Path(chemin.value)

    return Path.home() / "Documents"


class Receipt:

    def generate(self, ticket_id, plaque, entree, sortie, total, riverain=False):
        duree = sortie - entree
        date_paiement = datetime.now()

        dossier_reçus = _dossier_documents() / "Parking Valmont" / "receipts"
        dossier_reçus.mkdir(parents=True, exist_ok=True)
        filename = dossier_reçus / f"receipt_{ticket_id}.pdf"

        pdf = canvas.Canvas(str(filename), pagesize=(80 * mm, 130 * mm))

        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawCentredString(40 * mm, 120 * mm, "PARKING VALMONT")

        pdf.setFont("Helvetica", 10)
        pdf.drawCentredString(40 * mm, 112 * mm, "Reçu de paiement")
        pdf.line(5 * mm, 107 * mm, 75 * mm, 107 * mm)
        pdf.drawString(5 * mm, 98 * mm, f"Plaque : {plaque or 'Non renseignée'}")
        pdf.drawString(5 * mm, 88 * mm, f"Ticket : {ticket_id}")
        pdf.drawString(5 * mm, 78 * mm, f"Entrée : {entree:%d/%m/%Y %H:%M}")
        pdf.drawString(5 * mm, 68 * mm, f"Sortie : {sortie:%d/%m/%Y %H:%M}")
        pdf.drawString(5 * mm, 58 * mm, f"Durée : {duree}")
        pdf.drawString(5 * mm, 48 * mm, f"Payé le : {date_paiement:%d/%m/%Y %H:%M}")

        pdf.line(5 * mm, 42 * mm, 75 * mm, 42 * mm)

        if riverain:
            pdf.setFont("Helvetica", 9)
            pdf.drawCentredString(40 * mm, 35 * mm, "Réduction riverain -50 % appliquée")
            y_total = 26 * mm
        else:
            y_total = 32 * mm

        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawCentredString(40 * mm, y_total, f"TOTAL : {total:.2f} EUR")

        pdf.setFont("Helvetica", 10)
        pdf.drawCentredString(40 * mm, 16 * mm, "Merci pour votre visite !")
        pdf.save()

        return filename
