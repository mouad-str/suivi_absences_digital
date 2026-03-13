from collections import defaultdict

class AbsenceManager:
    """
    Service responsable de la génération de rapports et statistiques
    sur les absences, en lisant directement depuis la base JSON (dictionnaire).
    """

    def __init__(self, db):
        self.db = db

    def generer_rapport(self):
        """
        Génère un rapport formaté contenant les statistiques d'absences par stagiaire.
        """
        stagiaires = self.db.fetch_all("stagiaires")
        absences = self.db.fetch_all("absences")
        
        # Compter les absences par stagiaire_id
        # On ne compte que les statuts qui ne sont pas "present" ou on compte toute entrée d'absence comme une absence effective.
        absence_counts = defaultdict(int)
        for a in absences:
            # Si le status existe et est positif ou si c'est juste un log d'absence
            if a.get("status", "absent").lower() != "present" and "Présent" not in a.get("status", ""):
                absence_counts[str(a["stagiaire_id"])] += 1

        rapport = []
        for s in stagiaires:
            rapport.append({
                "ID / CEF": s.get("id", "N/A"),
                "Nom Complet": s.get("nom", "Inconnu"),
                "Niveau": s.get("niveau", "Non Défini"),
                "Classe": s.get("classe", "Non Assignée"),
                "Séances Ratées": absence_counts[str(s.get("id"))]
            })
            
        # Trier par nombre d'absences décroissant
        rapport.sort(key=lambda x: x["Séances Ratées"], reverse=True)
        return rapport

    def get_absences_by_niveau(self):
        """
        Retourne le nombre total d'absences groupées par niveau d'étude.
        Utile pour les graphiques circulaires.
        """
        stagiaires = self.db.fetch_all("stagiaires")
        absences = self.db.fetch_all("absences")
        
        # Map: stagiaire_id -> niveau
        niveaux_map = {str(s["id"]): s.get("niveau", "Non Défini") for s in stagiaires}
        
        stats = defaultdict(int)
        for a in absences:
            if a.get("status", "absent").lower() != "present" and "Présent" not in a.get("status", ""):
                st_id = str(a["stagiaire_id"])
                niveau = niveaux_map.get(st_id, "Inconnu")
                stats[niveau] += 1
                
        return dict(stats)

    def get_top_absent_classes(self, limit=5):
        """
        Retourne les classes ayant le plus fort taux d'absentéisme brut.
        Utile pour les graphiques en barres.
        """
        stagiaires = self.db.fetch_all("stagiaires")
        absences = self.db.fetch_all("absences")
        
        # Map: stagiaire_id -> classe
        classes_map = {str(s["id"]): s.get("classe", "Non Assignée") for s in stagiaires}
        
        stats = defaultdict(int)
        for a in absences:
            if a.get("status", "absent").lower() != "present" and "Présent" not in a.get("status", ""):
                st_id = str(a["stagiaire_id"])
                classe = classes_map.get(st_id, "Inconnue")
                stats[classe] += 1
                
        # Trier par nombre d'absences décroissant et limiter
        sorted_stats = sorted(stats.items(), key=lambda item: item[1], reverse=True)[:limit]
        return dict(sorted_stats)