import json
import os
import sys

# Ajouter le répertoire parent pour pouvoir importer 'services'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.database import Database

def migrate():
    print("🚀 Début de la migration de data.json vers smartattend.db...")
    db = Database()
    
    json_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data.json')
    
    if not os.path.exists(json_path):
        print(f"❌ Erreur: Aucune donnée à migrer, '{json_path}' n'existe pas.")
        return

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 1. Migrer les Admins
    admins = data.get("admins", [])
    for admin in admins:
        try:
            db.execute_query(
                "INSERT INTO users (role, nom, mot_de_passe) VALUES (?, ?, ?)",
                ("admin", admin.get("name"), admin.get("password", "admin"))
            )
            print(f"✔️ Admin '{admin.get('name')}' migré.")
        except Exception as e:
            print(f"❗ Erreur Admin: {e}")

    # 2. Migrer les Formateurs
    formateurs = data.get("formateurs", [])
    for formateur in formateurs:
        try:
            db.execute_query(
                "INSERT INTO users (role, nom, mot_de_passe) VALUES (?, ?, ?)",
                ("formateur", formateur.get("name"), formateur.get("password", "prof"))
            )
            print(f"✔️ Formateur '{formateur.get('name')}' migré.")
        except Exception as e:
            print(f"❗ Erreur Formateur: {e}")

    # 3. Migrer les Stagiaires
    stagiaires = data.get("stagiaires", [])
    for stagiaire in stagiaires:
        try:
            db.execute_query(
                "INSERT INTO stagiaires (id, nom, niveau, classe) VALUES (?, ?, ?, ?)",
                (stagiaire.get("id"), stagiaire.get("nom", "Inconnu"), stagiaire.get("niveau", "Technicien Spécialisé"), stagiaire.get("classe", "Non Assigné"))
            )
            print(f"✔️ Stagiaire '{stagiaire.get('nom')}' migré.")
            
            # Migrer les absences associées à ce stagiaire (anciennes dates sous forme de liste de strings)
            # Puisque dans JSON les absences sont souvent juste des dates ["2026-03-05"]
            for date_abs in stagiaire.get("absences", []):
                    # On insère une absence générique sans seance spécifique (ID=NULL autorisé)
                    db.execute_query(
                        "INSERT INTO absences (stagiaire_id, date_absence) VALUES (?, ?)",
                        (stagiaire.get("id"), date_abs)
                    )
        except Exception as e:
            print(f"❗ Erreur Stagiaire '{stagiaire.get('id')}': {e}")

    # 4. Migrer les Séances
    seances = data.get("seances", [])
    for seance in seances:
        try:
            db.execute_query(
                # L'ID forcé permet de garder la liaison avec les JSON d'absences "seance_id"
                "INSERT INTO seances (id, module, date) VALUES (?, ?, ?)",
                (seance.get("id"), seance.get("module"), seance.get("date"))
            )
            print(f"✔️ Séance '{seance.get('module')}' ({seance.get('id')}) migrée.")
        except Exception as e:
             print(f"❗ Erreur Seance '{seance.get('id')}': {e}")
             
    # 5. Migrer l'historique détaillé des Absences
    absences = data.get("absences", [])
    for abs_record in absences:
        try:
            # On cherche s'il y a une date dans la DB pour cette séance
            s_date = db.fetch_one("SELECT date FROM seances WHERE id = ?", (abs_record.get('seance_id'),))
            date_associee = s_date['date'] if s_date else "Inconnue"

            db.execute_query(
                "INSERT INTO absences (stagiaire_id, seance_id, date_absence) VALUES (?, ?, ?)",
                (str(abs_record.get('stagiaire_id')), abs_record.get('seance_id'), date_associee)
            )
            print(f"✔️ Absence liée à la séance {abs_record.get('seance_id')} migrée.")
        except Exception as e:
            print(f"❗ Erreur detail Absence: {e}")

    print("✅ Migration terminée avec succès ! Le fichier smartattend.db est prêt.")

if __name__ == "__main__":
    migrate()
