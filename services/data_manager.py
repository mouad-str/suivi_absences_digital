import json

class DataManager:

    def __init__(self, fichier="data.json"):
        self.fichier = fichier

    def charger(self):
        with open(self.fichier, "r") as f:
            return json.load(f)

    def sauvegarder(self, data):
        with open(self.fichier, "w") as f:
            json.dump(data, f, indent=4)

    def ajouter_utilisateur(self, utilisateur):
        data = self.charger()
        data["utilisateurs"].append(utilisateur)
        self.sauvegarder(data)

    def supprimer_utilisateur(self, id_utilisateur):
        data = self.charger()
        data["utilisateurs"] = [
            u for u in data["utilisateurs"] if u["id"] != id_utilisateur
        ]
        self.sauvegarder(data)

    def modifier_utilisateur(self, id_utilisateur, nouvelles_donnees):
        data = self.charger()

        for u in data["utilisateurs"]:
            if u["id"] == id_utilisateur:
                u.update(nouvelles_donnees)

        self.sauvegarder(data)