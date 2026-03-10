# SmartAttend - Gestionnaire d'Absences Digital

SmartAttend est une application de bureau conçue pour les centres de formation, permettant aux formateurs et à l'administration de gérer et suivre les absences des stagiaires grâce à des interfaces modernes et la technologie QR Code.

## 🌟 Fonctionnalités Principales

L'application est divisée en deux espaces distincts selon le rôle de l'utilisateur :

### 👨‍🏫 Espace Formateur
- **Appel Sécurisé** : Prise de présence manuelle ou en scannant massivement les QR codes des étudiants.
- **Tableau Intéractif** : Validation visuelle des absents/présents avec système de couleur.
- **Sélection de Séances** : Historisation des appels par module et par date.

### 👔 Espace Administrateur
- **Annuaire des Stagiaires** : Ajout, modification, et suppression (CRUD) des stagiaires.
- **Générateur QR** : Création et exportation des QR Codes uniques (basés sur le CEF) pour chaque étudiant en un clic.
- **Tableau de Bord Analytique** : Graphiques Matplotlib intégrés (répartition par niveau, top des classes les plus absentes).
- **Génération de Rapports** : Exportation globale des absences au format **Excel (CSV)** ou **PDF**.

---

## 🛠️ Stack Technologique

Le projet est entièrement codé en Python et n'a pas besoin de serveur web.
- **UI / Frontend** : `CustomTkinter` (Thème Dark/Light natif, widgets modernes)
- **Base de Données** : `SQLite3` (Stockage local léger et relationnel)
- **Graphiques** : `Matplotlib` (Statistiques et analytique visuelle)
- **Génération & Scan QR** : `qrcode`, `opencv-python` (cv2), `pyzbar`
- **Génération de Rapports** : `fpdf2` (PDF), `csv` (Excel)

---

## ⚙️ Installation et Prérequis

Assurez-vous d'avoir [Python 3.8+](https://www.python.org/downloads/) installé sur votre système Windows/Linux/Mac.

1. **Cloner le repository** ou télécharger le projet.
2. **Créer et activer un environnement virtuel (recommandé)** :
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux/Mac
   source .venv/bin/activate
   ```
3. **Installer les dépendances requises** :
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Assurez-vous d'installer `opencv-python`, `pyzbar` et `fpdf2` s'ils ne sont pas listés dans requirements.txt).*

---

## 🚀 Démarrage

Pour lancer l'application, exécutez le point d'entrée principal :

```bash
python main.py
```

*Note: Au premier démarrage, un fichier `smartattend.db` se créera automatiquement avec la structure de table requise.*

---

## 📂 Architecture du Projet

```text
suivi_absences_digital/
├── main.py                     # Point d'entrée de l'application
├── requirements.txt            # Dépendances Python
├── smartattend.db              # Base de données SQLite (Générée auto)
├── dashboards/                 # Interfaces Utilisateurs (Vues)
│   ├── admin_dashboard.py      # Espace Administrateur
│   └── formateur_dashboard.py  # Espace Formateur
├── models/                     # Classes de Données (OOP)
│   ├── admin.py
│   └── formateur.py
├── services/                   # Logique Métier & Outils
│   ├── database.py             # Singleton SQLite
│   ├── absence_manager.py      # Calcul Stats & Rapports
│   ├── qr_generator.py         # Génération d'images QR
│   ├── qr_scanner.py           # Décodage Webcam
│   └── report_generator.py     # Exports Excel/PDF
└── qrcodes/                    # Dossier d'export de l'admin
```

---

## 💡 Remarques et Pistes d'Évolutions

- L'exportation **PDF** nécessite l'installation de `fpdf2`.
- Le fonctionnement du **Scanner QR Code** requiert une webcam active et les bonnes dépendances C++ (généralement incluses sous Windows).
- **Prochaines étapes possibles** : Ajouter un système de login sécurisé reliant la DB MySQL/PostgreSQL distante pour synchroniser plusieurs postes.