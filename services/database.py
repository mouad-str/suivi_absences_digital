import json
import os
from threading import Lock

class Database:
    """
    Gestionnaire central qui manipule le fichier data.json à la place d'une BDD.
    Utilise Singleton + Thread Lock pour la sécurité d'accès.
    """
    _instance = None
    _lock = Lock()
    
    JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data.json')

    def __new__(cls, *args, **kwargs):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(Database, cls).__new__(cls)
                cls._instance.data = {}
                cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        """Charge les données depuis le fichier JSON en mémoire."""
        if not os.path.exists(self.JSON_PATH):
            # Structure par défaut si le fichier n'existe pas
            self.data = {
                "admins": [],
                "formateurs": [],
                "stagiaires": [],
                "seances": [],
                "absences": []
            }
            self._save_data()
            return

        with open(self.JSON_PATH, 'r', encoding='utf-8') as f:
            try:
                self.data = json.load(f)
            except json.JSONDecodeError:
                self.data = {"admins": [], "formateurs": [], "stagiaires": [], "seances": [], "absences": []}

    def _save_data(self):
        """Sauvegarde les données en mémoire dans le fichier JSON."""
        with open(self.JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    # --- Méthodes CRUD Génériques pour ressembler à un DB Manager ---

    def fetch_all(self, table_name):
        """Retourne tous les éléments d'une 'table' (clé du JSON)."""
        with self._lock:
            return list(self.data.get(table_name, []))

    def get_by_id(self, table_name, item_id, id_key="id"):
        """Trouve un élément par son ID dans une table spécifiée."""
        with self._lock:
            items = self.data.get(table_name, [])
            for item in items:
                if str(item.get(id_key)) == str(item_id):
                    return item
            return None

    def insert(self, table_name, item_dict):
        """Insère un nouvel élément dans la table spécifiée et sauvegarde."""
        with self._lock:
            if table_name not in self.data:
                self.data[table_name] = []
            
            self.data[table_name].append(item_dict)
            self._save_data()
            return True

    def update(self, table_name, item_id, updated_fields, id_key="id"):
        """Met à jour un élément existant via son ID."""
        with self._lock:
            items = self.data.get(table_name, [])
            for item in items:
                if str(item.get(id_key)) == str(item_id):
                    item.update(updated_fields)
                    self._save_data()
                    return True
            return False

    def delete(self, table_name, item_id, id_key="id"):
        """Supprime un élément via son ID."""
        with self._lock:
            items = self.data.get(table_name, [])
            initial_len = len(items)
            self.data[table_name] = [item for item in items if str(item.get(id_key)) != str(item_id)]
            
            if len(self.data[table_name]) != initial_len:
                self._save_data()
                return True
            return False

    def delete_absences(self, key, value):
        """Supprime les absences correspondant à une clé spécifique (ex: stagiaire_id ou seance_id)."""
        with self._lock:
            absences = self.data.get("absences", [])
            self.data["absences"] = [a for a in absences if str(a.get(key)) != str(value)]
            self._save_data()
