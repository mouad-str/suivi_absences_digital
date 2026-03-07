"""
Modèle Administrateur.
"""

class Admin:
    def __init__(self, id: str, nom: str, prenom: str, email: str, mot_de_passe: str):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.mot_de_passe = mot_de_passe

    def to_dict(self) -> dict:
        return {
            "id": self.id, "nom": self.nom, "prenom": self.prenom,
            "email": self.email, "mot_de_passe": self.mot_de_passe,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Admin":
        return cls(
            id=data["id"], nom=data["nom"], prenom=data["prenom"],
            email=data["email"], mot_de_passe=data["mot_de_passe"],
        )

    def verifier_mot_de_passe(self, mot_de_passe: str) -> bool:
        return self.mot_de_passe == mot_de_passe

    @property
    def nom_complet(self) -> str:
        return f{self.prenom} {self.nom}"

    def __repr__(self):
        return f"Admin(id={self.id}, nom={self.nom_complet})"