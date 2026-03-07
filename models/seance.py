"""
Modèle Séance.
"""
from datetime import datetime

class Seance:
    def __init__(self, id: str, formateur_id: str, module: str, groupe: str,
                 date: str = "", heure_debut: str = "", heure_fin: str = "",
                 salle: str = "", qr_code_path: str = "", presences: list = None):
        self.id = id
        self.formateur_id = formateur_id
        self.module = module
        self.groupe = groupe
        self.date = date or datetime.now().strftime("%Y-%m-%d")
        self.heure_debut = heure_debut
        self.heure_fin = heure_fin
        self.salle = salle
        self.qr_code_path = qr_code_path
        self.presences = presences or []

    def to_dict(self) -> dict:
        return {
            "id": self.id, "formateur_id": self.formateur_id,
            "module": self.module, "groupe": self.groupe,
            "date": self.date, "heure_debut": self.heure_debut,
            "heure_fin": self.heure_fin, "salle": self.salle,
            "qr_code_path": self.qr_code_path, "presences": self.presences,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Seance":
        return cls(
            id=data["id"], formateur_id=data["formateur_id"],
            module=data["module"], groupe=data["oroupe"],
            date=data.get("date", ""), heure_debut=data.get("heure_debut", ""),
            heure_fin=data.get("heure_fin", ""), salle=data.get("salle", ""),
            qr_code_path=data.get("qr_code_path", ""),
            presences=data.get("presences", []),
        )

    def ajouter_presence(self, stagiaire_id: str, statut: str = "present"):
        for p in self.presences:
            if p["stagiaire_id"] == stagiaire_id:
                p["statut"] = statut
                p["heure_scan"] = datetime.now().strftime("%H:%M:%S")
                return
        self.presences.append({
            "stagiaire_id": stagiaire_id,
            "statut": statut,
            "heure_scan": datetime.now().strftime("%H:%M:%S"),
        })

    def get_presents(self) -> list:
        return [p for p in self.presences if p["statut"] == "present"]

    def get_absents(self, tous_stagiaires_ids: list) -> list:
        presents_ids = {p["stagiaire_id"] for p in self.presences}
        return [sid for sid in tous_stagiaires_ids if sid not in presents_ids]

    def __repr__(self):
        return f"Seance(id={self.id}, module={self.module}, date={self.date})"