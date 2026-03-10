import sqlite3
import os
from datetime import datetime
from threading import Lock

class Database:
    """
    Gestionnaire central de la base de données SQLite pour SmartAttend.
    Utilise Singleton + Thread Lock pour la sécurité d'accès.
    """
    _instance = None
    _lock = Lock()
    
    # Chemin vers le fichier DB dans le répertoire du projet
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'smartattend.db')

    def __new__(cls, *args, **kwargs):
        # Implémentation du pattern Singleton pour n'avoir qu'une seule instance DB active
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Database, cls).__new__(cls)
                cls._instance._init_db()
        return cls._instance

    def _init_db(self):
        """Initialise la connexion et crée les tables si elles n'existent pas."""
        self.connection = sqlite3.connect(self.DB_PATH, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row # Permet d'accéder aux colonnes par nom via d['nom']
        self._create_tables()

    def _create_tables(self):
        """Crée la structure de base (Schema) si la DB est nouvelle."""
        cursor = self.connection.cursor()
        
        # Table Utilisateurs (Admins et Formateurs)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL, -- 'admin' ou 'formateur'
            nom TEXT NOT NULL,
            mot_de_passe TEXT NOT NULL
        )
        ''')

        # Table Stagiaires
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS stagiaires (
            id TEXT PRIMARY KEY, -- Le CEF sert de ID unique
            nom TEXT NOT NULL,
            niveau TEXT,
            classe TEXT
        )
        ''')

        # Table Séances
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS seances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module TEXT NOT NULL,
            date TEXT NOT NULL
        )
        ''')

        # Table Absences (Table de liaison Stagiaire - Séance - Date)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS absences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stagiaire_id TEXT NOT NULL,
            seance_id INTEGER,
            date_absence TEXT NOT NULL,
            FOREIGN KEY(stagiaire_id) REFERENCES stagiaires(id),
            FOREIGN KEY(seance_id) REFERENCES seances(id)
        )
        ''')

        self.connection.commit()

    def get_connection(self):
        return self.connection
        
    def execute_query(self, query, params=()):
        """Méthode d'aide pour exécuter une requête d'écriture (INSERT/UPDATE/DELETE)"""
        with self._lock:
            cursor = self.connection.cursor()
            try:
                cursor.execute(query, params)
                self.connection.commit()
                return cursor.lastrowid
            except Exception as e:
                self.connection.rollback()
                raise e
            finally:
                cursor.close()

    def fetch_all(self, query, params=()):
        """Méthode d'aide pour exécuter une requête de lecture multiple (SELECT)"""
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            results = [dict(row) for row in cursor.fetchall()]
            cursor.close()
            return results

    def fetch_one(self, query, params=()):
        """Méthode d'aide pour exécuter une requête de lecture unique (SELECT)"""
        with self._lock:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            row = cursor.fetchone()
            cursor.close()
            return dict(row) if row else None
