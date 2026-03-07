"""
Modèle Stagiaire.
"""

class Stagiaire:
    def __init__(self, id: str, nom: str, prenom: str, email: str,
                 mot_de_passe: str, groupe: str = "", filiere: str = "", annee: str = ""):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.mot_de_passe = mot_de_passe
        self.groupe = groupe
        self.filiere = filiere
        self.annee = annee

    def to_dict(self) -> dict:
        return {
           "id": self.id, "nom": self.nom, "prenom": self.prenom,
           "email": self.email, "mot_de_passe": self.mot_de_passe,
           "groupe": self.groupe, "filiere": self.filiere, "annee": self.annee,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Stagiaire":
        return cls(
            id=data["id"], nom=data["nom"], prenom=data["prenom"],
            email=data["email"], mot_de_passe=data["mot_de_passe"],
            groupe=data.get("groupe", ""), filiere=data.get("filiere", ""),
            annee=data.get("annee", ""),
        )

    def verifier_mot_de_passe(self, mot_de_passe: str) -> bool:
        return self.mot_de_passe == mot_de_passe

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"

    def __repr__(self):
        return f"Stagiaire(id={self.id}, nom={self.nom_complet}, groupe={self.groupe})"