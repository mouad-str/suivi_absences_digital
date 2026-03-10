import csv
import os
from fpdf import FPDF
from datetime import datetime

class ReportGenerator:
    """
    Service responsable de la génération et sauvegarde des rapports (Excel/CSV et PDF).
    """

    @staticmethod
    def export_to_csv(data, filepath):
        """
        Exporte une liste de dictionnaires vers un fichier CSV compatible Excel (utf-8-sig).
        `data` doit ressembler à: [{'ID': '...', 'Nom': '...', 'Niveau': '...', 'Classe': '...', 'Absences': 2}]
        """
        if not data:
            raise ValueError("Aucune donnée à exporter.")
            
        keys = data[0].keys()
        
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys, delimiter=';')
            dict_writer.writeheader()
            dict_writer.writerows(data)

    @staticmethod
    def export_to_pdf(data, filepath):
        """
        Exporte une table de données vers un fichier PDF stylisé.
        """
        if not data:
            raise ValueError("Aucune donnée à exporter.")

        pdf = FPDF()
        pdf.add_page()
        
        # En-tête du document
        pdf.set_font("helvetica", "B", 16)
        pdf.cell(0, 10, "Rapport Global des Absences", align="C")
        pdf.ln(15)
        
        pdf.set_font("helvetica", "I", 10)
        date_generation = datetime.now().strftime("%d/%m/%Y à %H:%M")
        pdf.cell(0, 10, f"Généré le : {date_generation}", align="R")
        pdf.ln(10)

        # En-têtes du tableau
        pdf.set_font("helvetica", "B", 10)
        pdf.set_fill_color(200, 220, 255) # Bleu clair
        
        headers = list(data[0].keys())
        
        # Simple calcul de largeur (ajustable)
        col_widths = [30, 60, 40, 40, 20] # Pour ID, Nom, Niveau, Classe, Abs
        if len(headers) != len(col_widths):
             col_widths = [190 / len(headers)] * len(headers)

        for i, header in enumerate(headers):
            pdf.cell(col_widths[i], 10, str(header), border=1, align="C", fill=True)
        pdf.ln()

        # Lignes de données
        pdf.set_font("helvetica", "", 10)
        for row in data:
            for i, key in enumerate(headers):
                val = str(row[key])
                pdf.cell(col_widths[i], 10, val, border=1, align="L" if i > 0 else "C")
            pdf.ln()

        pdf.output(filepath)
