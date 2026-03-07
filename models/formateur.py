"""
Modèle Formateur.
"""

class Formateur:
    def __init__(self, id: str, nom: str, prenom: str, email: str,
                 mot_de_passe: str, specialite: str = "", modules: list = None):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.mot_de_passe = mot_de_passe
        self.specialite = specialite
        self.modules = modules or []

    def to_dict(self) -> dict:
        return {
            "id": self.id, "nom": self.nom, "prenom": self.prenom,
            "email": self.email, "mot_de_passe": self.mot_de_passe,
            "specialite": self.specialite, "modules": self.modules,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Formateur":
        return cls(
            id=data["id"], nom=data["nom"], prenom=data["prenom"],
            email=data["email"], mot_de_passe=data["mot_de_passe"],
            specialite=data.get("specialite", ""), modules=data.get("modules", []),
        )

    def verifier_mot_de_passe(self, mot_de_passe: str) -> bool:
        return self.mot_de_passe == mot_de_passe

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"

    def __repr__(self):
        return f"Formateur(id={self.id}, nom={self.nom_complet}, specialite={self.specialite})"