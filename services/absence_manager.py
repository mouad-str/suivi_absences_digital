class AbsenceManager:
    """
    Service responsable de la génération de rapports et statistiques
    sur les absences, en interrogeant directement la base SQLite.
    """

    def __init__(self, db):
        self.db = db

    def generer_rapport(self):
        """
        Génère un rapport formaté contenant les statistiques d'absences par stagiaire.
        """
        query = '''
            SELECT s.id, s.nom, s.niveau, s.classe, COUNT(a.id) as absences
            FROM stagiaires s
            LEFT JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.id, s.nom, s.niveau, s.classe
            ORDER BY absences DESC
        '''
        results = self.db.fetch_all(query)
        
        rapport = []
        for r in results:
            rapport.append({
                "ID / CEF": r["id"],
                "Nom Complet": r["nom"],
                "Niveau": r["niveau"],
                "Classe": r["classe"],
                "Séances Ratées": r["absences"]
            })

        return rapport

    def get_absences_by_niveau(self):
        """
        Retourne le nombre total d'absences groupées par niveau d'étude.
        Utile pour les graphiques circulaires.
        """
        query = '''
            SELECT s.niveau, COUNT(a.id) as total_absences
            FROM stagiaires s
            JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.niveau
        '''
        results = self.db.fetch_all(query)
        return {r["niveau"]: r["total_absences"] for r in results}

    def get_top_absent_classes(self, limit=5):
        """
        Retourne les classes ayant le plus fort taux d'absentéisme brut.
        Utile pour les graphiques en barres.
        """
        query = '''
            SELECT s.classe, COUNT(a.id) as total_absences
            FROM stagiaires s
            JOIN absences a ON s.id = a.stagiaire_id
            GROUP BY s.classe
            ORDER BY total_absences DESC
            LIMIT ?
        '''
        results = self.db.fetch_all(query, (limit,))
        return {r["classe"]: r["total_absences"] for r in results}