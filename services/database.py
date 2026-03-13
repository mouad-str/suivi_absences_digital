import sqlite3
import os
from threading import Lock

class Database:
    """
    Gestionnaire central SQLite pour SmartAttend.
    Utilise Singleton + Thread Lock pour la sécurité d'accès.
    """
    _instance = None
    _lock = Lock()
    
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'smartattend.db')

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Database, cls).__new__(cls)
                cls._instance._init_db()
        return cls._instance

    def _get_connection(self):
        """Retourne une connexion à la base de données avec support des dictionnaires."""
        conn = sqlite3.connect(self.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialise la structure de la base de données si elle n'existe pas."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Table des Utilisateurs (Admins et Formateurs)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nom TEXT UNIQUE NOT NULL,
                    mot_de_passe TEXT NOT NULL,
                    role TEXT CHECK(role IN ('admin', 'formateur')) NOT NULL
                )
            ''')
            
            # Table des Stagiaires
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stagiaires (
                    id TEXT PRIMARY KEY,
                    nom TEXT NOT NULL,
                    niveau TEXT NOT NULL,
                    classe TEXT NOT NULL
                )
            ''')
            
            # Table des Séances
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS seances (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    module TEXT NOT NULL,
                    date TEXT NOT NULL
                )
            ''')
            
            # Table des Absences
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS absences (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    stagiaire_id TEXT NOT NULL,
                    seance_id INTEGER NOT NULL,
                    date_absence TEXT NOT NULL,
                    status TEXT DEFAULT 'Absent',
                    FOREIGN KEY (stagiaire_id) REFERENCES stagiaires (id),
                    FOREIGN KEY (seance_id) REFERENCES seances (id)
                )
            ''')
            
            # Données de test initiales si la table users est vide
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO users (nom, mot_de_passe, role) VALUES (?, ?, ?)", 
                             ("Admin", "admin123", "admin"))
                cursor.execute("INSERT INTO users (nom, mot_de_passe, role) VALUES (?, ?, ?)", 
                             ("Formateur", "prof123", "formateur"))
            
            conn.commit()

    def execute_query(self, query, params=()):
        """Exécute une requête (INSERT, UPDATE, DELETE)."""
        with self._lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                return cursor.lastrowid

    def fetch_all(self, query, params=()):
        """Récupère tous les résultats d'une requête SELECT."""
        with self._lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, query, params=()):
        """Récupère un seul résultat d'une requête SELECT."""
        with self._lock:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                row = cursor.fetchone()
                return dict(row) if row else None

