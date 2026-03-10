import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from services.database import Database
from dashboards.admin_dashboard import AdminDashboard
# Note: formateur_dashboard will be imported here when created

# Configuration globale pour assurer la cohérence
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class LoginScreen(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SmartAttend - Connexion")
        self.geometry("500x600")
        self.resizable(False, False)
        
        # Centrer la fenêtre sur l'écran
        self.eval('tk::PlaceWindow . center')

        self.db = Database()

        # Construction de l'UI
        self._creer_widgets()

    def _creer_widgets(self):
        # Frame Principal au centre
        self.main_frame = ctk.CTkFrame(self, corner_radius=15, width=400, height=500)
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Logo / Titre
        self.lbl_logo = ctk.CTkLabel(self.main_frame, text="🔒 SmartAttend", font=ctk.CTkFont(size=32, weight="bold"))
        self.lbl_logo.pack(pady=(40, 20))
        
        self.lbl_subtitle = ctk.CTkLabel(self.main_frame, text="Veuillez vous connecter à votre espace", font=ctk.CTkFont(size=14), text_color="gray")
        self.lbl_subtitle.pack(pady=(0, 40))

        # Champ Utilisateur
        self.lbl_user = ctk.CTkLabel(self.main_frame, text="Nom d'utilisateur (Admin ou Formateur) :", anchor="w")
        self.lbl_user.pack(padx=40, anchor="w", pady=(0, 5))
        
        self.entry_user = ctk.CTkEntry(self.main_frame, width=320, height=40, placeholder_text="Ex: Admin System")
        self.entry_user.pack(padx=40, pady=(0, 20))

        # Champ Mot de passe
        self.lbl_pwd = ctk.CTkLabel(self.main_frame, text="Mot de passe :", anchor="w")
        self.lbl_pwd.pack(padx=40, anchor="w", pady=(0, 5))
        
        self.entry_pwd = ctk.CTkEntry(self.main_frame, width=320, height=40, placeholder_text="Votre mot de passe", show="*")
        self.entry_pwd.pack(padx=40, pady=(0, 30))
        
        # Relier la touche Entrée au bouton de connexion
        self.entry_pwd.bind("<Return>", lambda event: self.verifier_connexion())

        # Bouton Connexion
        self.btn_login = ctk.CTkButton(self.main_frame, text="🔑 Se Connecter", height=45, width=320,
                                       font=ctk.CTkFont(size=16, weight="bold"),
                                       command=self.verifier_connexion)
        self.btn_login.pack(padx=40, pady=(0, 40))

    def verifier_connexion(self):
        username = self.entry_user.get().strip()
        password = self.entry_pwd.get().strip()

        if not username or not password:
            messagebox.showwarning("Erreur", "Veuillez remplir tous les champs.")
            return

        # Vérification base de données
        user = self.db.fetch_one("SELECT id, role, nom FROM users WHERE nom = ? AND mot_de_passe = ?", (username, password))
        
        if user:
            role = user["role"]
            if role == "admin":
                self._lancer_admin_dashboard()
            elif role == "formateur":
                # On passe un dictionnaire simplifié
                self._lancer_formateur_dashboard({"id": user["id"], "name": user["nom"]})
        else:
            # Si echec
            messagebox.showerror("Accès Refusé", "Identifiant ou mot de passe incorrect.")

    def _lancer_admin_dashboard(self):
        self.withdraw() # Cacher la fenêtre de login
        self.current_app = AdminDashboard(master=self)
        self.current_app.run()
        
    def _lancer_formateur_dashboard(self, formateur_data):
        self.withdraw()
        
        # Importation locale pour éviter boucle d'import
        from dashboards.formateur_dashboard import FormateurDashboard
        
        self.current_app = FormateurDashboard(formateur_data, master=self)
        self.current_app.run()

    def run(self):
        self.mainloop()
