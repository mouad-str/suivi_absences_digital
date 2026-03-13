import tkinter as tk
from tkinter import messagebox, ttk
import customtkinter as ctk

from services.database import Database
from services.absence_manager import AbsenceManager
from services.qr_scanner import QRScanner
from models.formateur import Formateur

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class FormateurDashboard(ctk.CTkToplevel):
    """
    Tableau de bord pour les formateurs permettant la prise de présences.
    """

    def __init__(self, formateur_data, master=None):
        super().__init__(master=master)

        self.formateur_data = formateur_data
        
        self.title("SmartAttend - Espace Formateur")
        self.geometry("1000x600")
        self.minsize(800, 500)

        self.db = Database()
        self.absence_manager = AbsenceManager(self.db)
        
        # Initialisation du modèle formateur avec les données connectées
        self.formateur_actuel = Formateur(
            id_formateur=self.formateur_data.get("id"),
            nom=self.formateur_data.get("name"),
            email="prof@smartattend.com" # Placeholder
        )

        self._creer_widgets()

    def _creer_widgets(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # === 1. BARRE LATERALE ===
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SmartAttend", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.role_lbl = ctk.CTkLabel(self.sidebar_frame, text="👨‍🏫 ESPACE FORMATEUR", font=ctk.CTkFont(size=10, weight="bold"), text_color="#10b981")
        self.role_lbl.grid(row=1, column=0, padx=20, pady=(0, 5))

        self.user_lbl = ctk.CTkLabel(self.sidebar_frame, text=self.formateur_actuel.nom, font=ctk.CTkFont(size=14))
        self.user_lbl.grid(row=2, column=0, padx=20, pady=(0, 30))

        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text="✅ Faire l'Appel", 
                                           command=self.charger_seances, fg_color="transparent", 
                                           text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.btn_dashboard.grid(row=3, column=0, padx=20, pady=10)

        self.btn_logout = ctk.CTkButton(self.sidebar_frame, text="🚪 Déconnexion", 
                                        command=self.se_deconnecter, fg_color="#ef4444", hover_color="#dc2626")
        self.btn_logout.grid(row=6, column=0, padx=20, pady=20)


        # === 2. ZONE PRINCIPALE ===
        self.main_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_rowconfigure(2, weight=1) 
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Header -> Selection Seance
        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.titre = ctk.CTkLabel(self.header_frame, text="Prise des Présences", font=ctk.CTkFont(size=26, weight="bold"))
        self.titre.pack(side="left")

        self.combo_seances = ctk.CTkOptionMenu(self.header_frame, values=["Selectionnez une séance..."])
        self.combo_seances.pack(side="right", padx=10)
        
        self.btn_load_students = ctk.CTkButton(self.header_frame, text="Charger Élèves", command=self.charger_eleves, width=120)
        self.btn_load_students.pack(side="right")

        # Table des Stagiaires
        self.table_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.table_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 15))
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
        
        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("Treeview.Formateur", 
                             background="#2b2b2b", foreground="white", rowheight=40, 
                             fieldbackground="#2b2b2b", font=('Segoe UI', 12), borderwidth=0)
        self.style.map('Treeview.Formateur', background=[('selected', '#1f538d')])
        self.style.configure("Treeview.Formateur.Heading", background="#333333", foreground="white", 
                             font=('Segoe UI', 12, 'bold'), relief="flat")

        self.table = ttk.Treeview(self.table_frame, columns=("cef", "nom", "status"), show="headings", style="Treeview.Formateur")
        self.table.heading("cef", text="CEF")
        self.table.heading("nom", text="Nom Complet")
        self.table.heading("status", text="Statut Actuel (Double-clic pour changer)")

        self.table.column("cef", anchor="center", width=100)
        self.table.column("nom", anchor="w", width=350)
        self.table.column("status", anchor="center", width=200)
        
        # Double clic pour toggle Present/Absent
        self.table.bind("<Double-1>", self.toggle_status)
        
        self.scrollbar = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscroll=self.scrollbar.set)
        
        self.table.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        # Footer Actions
        self.action_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.action_frame.grid(row=3, column=0, sticky="ew")

        self.btn_scanner = ctk.CTkButton(self.action_frame, text="📷 Scanner QR", command=self.ouvrir_scanner, fg_color="#3b82f6", hover_color="#2563eb")
        self.btn_scanner.pack(side="left", padx=(0, 10))

        self.btn_marquer_tous_p = ctk.CTkButton(self.action_frame, text="✔️ Tous Présents", command=lambda: self.marquer_tous("Présent"), fg_color="#10b981", hover_color="#059669")
        self.btn_marquer_tous_p.pack(side="left", padx=10)
        
        self.btn_marquer_tous_a = ctk.CTkButton(self.action_frame, text="❌ Tous Absents", command=lambda: self.marquer_tous("Absent"), fg_color="#f59e0b", hover_color="#d97706")
        self.btn_marquer_tous_a.pack(side="left", padx=10)

        self.btn_save = ctk.CTkButton(self.action_frame, text="💾 Enregistrer l'Appel", command=self.sauvegarder_appel, fg_color="#6366f1", hover_color="#4f46e5", width=200)
        self.btn_save.pack(side="right")

        # Initialisation Data
        self.charger_seances()

    def charger_seances(self):
        seances = self.db.fetch_all("SELECT id, module, date FROM seances")
        
        if not seances:
            self.combo_seances.configure(values=["Aucune séance trouvée"])
            return
            
        # Format: "ID - Module (Date)"
        values = [f"{s.get('id', 'N/A')} - {s.get('module', 'Inconnu')} ({s.get('date', '')})" for s in seances]
        self.combo_seances.configure(values=values)
        if values:
            self.combo_seances.set(values[0])

    def charger_eleves(self):
        seance_str = self.combo_seances.get()
        if not seance_str or "Aucune" in seance_str or "Selectionnez" in seance_str:
            messagebox.showwarning("Attention", "Veuillez sélectionner une séance valide.")
            return

        for row in self.table.get_children():
            self.table.delete(row)

        stagiaires = self.db.fetch_all("SELECT id, nom FROM stagiaires")

        # Par défaut, tout le monde est considéré présent au chargement s'il n'y a pas d'historique
        for s in stagiaires:
            cef = s.get("id", "N/A")
            nom = s.get("nom", "Inconnu")
            self.table.insert("", "end", values=(cef, nom, "✔️ Présent"), tags=('present',))

        self.table.tag_configure('present', foreground='#10b981')
        self.table.tag_configure('absent', foreground='#ef4444')

    def toggle_status(self, event):
        item = self.table.selection()[0]
        valeurs = self.table.item(item, "values")
        
        status_actuel = valeurs[2]
        
        if "Présent" in status_actuel:
            nouveau_status = "❌ Absent"
            nouveau_tag = "absent"
        else:
            nouveau_status = "✔️ Présent"
            nouveau_tag = "present"
            
        self.table.item(item, values=(valeurs[0], valeurs[1], nouveau_status), tags=(nouveau_tag,))

    def marquer_tous(self, statut):
        for item in self.table.get_children():
            valeurs = self.table.item(item, "values")
            nouveau_status = "✔️ Présent" if statut == "Présent" else "❌ Absent"
            nouveau_tag = "present" if statut == "Présent" else "absent"
            self.table.item(item, values=(valeurs[0], valeurs[1], nouveau_status), tags=(nouveau_tag,))

    def sauvegarder_appel(self):
        if not self.table.get_children():
            messagebox.showwarning("Attention", "La liste est vide. Chargez les élèves d'abord.")
            return
            
        seance_str = self.combo_seances.get()
        seance_id = seance_str.split(" - ")[0] # Extraction de l'ID en string
        date_str = seance_str.split("(")[-1].replace(")", "")

        # 1. On supprime les anciennes entrées d'absence pour cette séance
        self.db.execute_query("DELETE FROM absences WHERE seance_id = ?", (seance_id,))

        # 2. On insère les nouvelles absences
        for item in self.table.get_children():
            valeurs = self.table.item(item, "values")
            cef = valeurs[0]
            status = valeurs[2]
            
            # Si le formateur a marqué "Absent"
            if "Absent" in status:
                self.db.execute_query("INSERT INTO absences (stagiaire_id, seance_id, date_absence, status) VALUES (?, ?, ?, ?)",
                                   (cef, seance_id, date_str, "Absent"))

        messagebox.showinfo("Succès", f"L'appel pour la séance {seance_id} a été enregistré avec succès.")

    def ouvrir_scanner(self):
        scanner = QRScanner(self, self._on_qr_scanned)
        scanner.start_scanner()

    def _on_qr_scanned(self, stagiaire_id):
        # Recherche du stagiaire dans la liste
        trouve = False
        nom = "Inconnu"
        for item in self.table.get_children():
            valeurs = self.table.item(item, "values")
            if str(valeurs[0]) == str(stagiaire_id):
                nom = valeurs[1]
                self.table.item(item, values=(valeurs[0], valeurs[1], "✔️ Présent"), tags=('present',))
                self.table.see(item) # Scroll auto jusqu'à l'objet
                self.table.selection_set(item) # Surligner
                trouve = True
                break
        
        if trouve:
            messagebox.showinfo("Présence Validée", f"Le stagiaire {nom} ({stagiaire_id}) a été marqué PRÉSENT.")
        else:
            messagebox.showerror("Non Trouvé", f"Le stagiaire ID {stagiaire_id} ne fait pas partie de cette séance.")

    def se_deconnecter(self):
        self.destroy()
        if self.master:
            self.master.deiconify()
            self.master.entry_pwd.delete(0, 'end')

    def run(self):
        self.lift()
        self.focus_force()
