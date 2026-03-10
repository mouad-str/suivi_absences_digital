import logging
from typing import Dict, Any, List, Union

# Configuration du logger pour cette classe
logger = logging.getLogger("AdminModel")
logger.setLevel(logging.INFO)

class Admin:
    """
    Modèle représentant un Administrateur dans le système de suivi des absences.
    
    Responsabilités principales:
    - Gestion des utilisateurs (CRUD)
    - Génération de codes QR pour les badges
    - Visualisation des rapports d'absences
    """

    def __init__(self, id_admin: Union[int, str], nom: str, email: str):
        """
        Initialise un objet Admin.

        Args:
            id_admin: L'identifiant unique de l'administrateur.
            nom: Le nom complet de l'administrateur.
            email: L'adresse email professionnelle de l'administrateur.
        """
        self.id_admin = id_admin
        self.nom = nom
        self.email = email
        logger.info(f"Objet Admin initialisé : {self.nom} (ID: {self.id_admin})")

    def creer_utilisateur(self, data_manager: Any, utilisateur: Dict[str, Any]) -> bool:
        """
        Crée un nouvel utilisateur (stagiaire ou formateur) dans le système.

        Args:
            data_manager: Le gestionnaire d'accès aux données.
            utilisateur: Dictionnaire contenant les données de l'utilisateur.
            
        Returns:
            bool: True si l'opération réussit, False sinon.
        """
        try:
            data_manager.ajouter_utilisateur(utilisateur)
            logger.info(f"[{self.nom}] a créé un nouvel utilisateur avec succès.")
            return True
        except Exception as e:
            logger.error(f"[{self.nom}] Échec de la création de l'utilisateur: {e}")
            return False

    def supprimer_utilisateur(self, data_manager: Any, id_utilisateur: Union[int, str]) -> bool:
        """
        Supprime un utilisateur du système.

        Args:
            data_manager: Le gestionnaire d'accès aux données.
            id_utilisateur: L'ID de l'utilisateur cible à supprimer.
            
        Returns:
            bool: True si la suppression réussit, False sinon.
        """
        try:
            data_manager.supprimer_utilisateur(id_utilisateur)
            logger.info(f"[{self.nom}] a supprimé l'utilisateur ID {id_utilisateur}.")
            return True
        except Exception as e:
            logger.error(f"[{self.nom}] Échec de la suppression de l'utilisateur ID {id_utilisateur}: {e}")
            return False

    def modifier_utilisateur(self, data_manager: Any, id_utilisateur: Union[int, str], nouvelles_donnees: Dict[str, Any]) -> bool:
        """
        Met à jour les données d'un utilisateur existant.

        Args:
            data_manager: Le gestionnaire d'accès aux données.
            id_utilisateur: L'ID de l'utilisateur cible.
            nouvelles_donnees: Les informations mises à jour.
            
        Returns:
            bool: True si la modification réussit, False sinon.
        """
        try:
            data_manager.modifier_utilisateur(id_utilisateur, nouvelles_donnees)
            logger.info(f"[{self.nom}] a modifié l'utilisateur ID {id_utilisateur}.")
            return True
        except Exception as e:
            logger.error(f"[{self.nom}] Échec de la modification de l'utilisateur ID {id_utilisateur}: {e}")
            return False

    def voir_rapport_absences(self, absence_manager: Any) -> List[Dict[str, Any]]:
        """
        Consulte et récupère le rapport détaillé des absences.

        Args:
            absence_manager: Le gestionnaire responsable des statistiques d'absence.
            
        Returns:
            Une liste de dictionnaires contenant les données du rapport.
        """
        logger.info(f"[{self.nom}] a généré/consulté le rapport d'absences.")
        return absence_manager.generer_rapport()

    def generer_qr(self, qr_generator: Any, stagiaire_id: Union[int, str]) -> str:
        """
        Ordonne la génération d'un QR code pour un stagiaire spécifique.

        Args:
            qr_generator: Le service en charge de créer les images QR.
            stagiaire_id: L'ID du stagiaire.
            
        Returns:
            str: Le chemin d'accès au fichier QR code généré.
        """
        chemin_fichier = qr_generator.generer_qr(stagiaire_id)
        logger.info(f"[{self.nom}] a généré un QR code pour le stagiaire ID {stagiaire_id} -> {chemin_fichier}")
        return chemin_fichier

    def __str__(self) -> str:
        return f"<Admin: {self.nom} | Email: {self.email}>"