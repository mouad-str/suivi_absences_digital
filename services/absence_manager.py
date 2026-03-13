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
        Utilise une jointure SQL pour plus d'efficacité.
        """
        query = """
            SELECT s.id, s.nom, s.niveau, s.classe, COUNT(a.id) as absences_count
            FROM stagiaires s
            LEFT JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.id
            ORDER BY absences_count DESC
        """
        results = self.db.fetch_all(query)
        
        rapport = []
        for r in results:
            rapport.append({
                "ID / CEF": r["id"],
                "Nom Complet": r["nom"],
                "Niveau": r["niveau"],
                "Classe": r["classe"],
                "Séances Ratées": r["absences_count"]
            })
        return rapport

    def get_absences_by_niveau(self):
        """
        Retourne le nombre total d'absences groupées par niveau d'étude.
        """
        query = """
            SELECT s.niveau, COUNT(a.id) as count
            FROM stagiaires s
            JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.niveau
        """
        results = self.db.fetch_all(query)
        return {r["niveau"]: r["count"] for r in results}

    def get_top_absent_classes(self, limit=5):
        """
        Retourne les classes ayant le plus fort taux d'absentéisme brut.
        """
        query = """
            SELECT s.classe, COUNT(a.id) as count
            FROM stagiaires s
            JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.classe
            ORDER BY count DESC
            LIMIT ?
        """
        results = self.db.fetch_all(query, (limit,))
        return {r["classe"]: r["count"] for r in results}