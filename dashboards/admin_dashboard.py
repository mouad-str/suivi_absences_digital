import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import customtkinter as ctk

# Importations pour les Graphiques
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from services.database import Database
from services.absence_manager import AbsenceManager
from services.qr_generator import generer_qr
from services.report_generator import ReportGenerator
from models.admin import Admin

# --- Configuration Globale de CustomTkinter ---
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"


class AdminDashboard(ctk.CTkToplevel):
    """
    Tableau de bord Administrateur, interface très premium et stylisée avec CustomTkinter.
    """

    def __init__(self, master=None):
        super().__init__(master=master)

        # Configuration de la fenêtre principale
        self.title("SmartAttend - Espace Administrateur")
        self.geometry("1100x650")
        self.minsize(900, 500)

        # Initialisation des gestionnaires base de donnees et Admin Actuel
        self.db = Database()
        self.absence_manager = AbsenceManager(self.db)
        self.admin_actuel = Admin(id_admin=1, nom="Directeur Administratif", email="admin@smartattend.com")

        # Configuration de la grille principale (Sidebar + Main View)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # === 1. BARRE LATERALE (Sidebar) ===
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1) # Espace vide en bas

        # Logo / Titre Sidebar
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SmartAttend", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.admin_lbl = ctk.CTkLabel(self.sidebar_frame, text=f"👤 {self.admin_actuel.nom}", font=ctk.CTkFont(size=10))
        self.admin_lbl.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")

        # Boutons Sidebar
        self.btn_dashboard = ctk.CTkButton(self.sidebar_frame, text="👥 Gestion Stagiaires", 
                                           command=self.charger_table, fg_color="transparent", 
                                           text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.btn_dashboard.grid(row=2, column=0, padx=20, pady=10)

        self.btn_stats = ctk.CTkButton(self.sidebar_frame, text="📈 Statistiques", 
                                       command=self.afficher_statistiques, fg_color="transparent", 
                                       text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.btn_stats.grid(row=3, column=0, padx=20, pady=10)

        self.btn_rapports = ctk.CTkButton(self.sidebar_frame, text="📊 Gérer Rapports", 
                                          command=self.afficher_rapports, fg_color="transparent", 
                                          text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"), anchor="w")
        self.btn_rapports.grid(row=4, column=0, padx=20, pady=10)
        
        # Switch Mode Nuit/Jour en bas
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Mode d'Apparence :", anchor="w")
        self.appearance_mode_label.grid(row=6, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Dark", "Light", "System"],
                                                                       command=self.change_appearance_mode_event)
        self.appearance_mode_optionemenu.grid(row=7, column=0, padx=20, pady=(10, 20))

        # Bouton Déconnexion
        self.btn_logout = ctk.CTkButton(self.sidebar_frame, text="🚪 Déconnexion", 
                                        command=self.se_deconnecter, fg_color="#ef4444", hover_color="#dc2626")
        self.btn_logout.grid(row=8, column=0, padx=20, pady=(0, 20))


        # === 2. ZONE PRINCIPALE (Main View Container) ===
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Sous-Vue 1: Annuaire
        self.frame_annuaire = ctk.CTkFrame(self.main_container, corner_radius=10, fg_color="transparent")
        self.frame_annuaire.grid(row=0, column=0, sticky="nsew")
        self.frame_annuaire.grid_rowconfigure(1, weight=1)
        self.frame_annuaire.grid_columnconfigure(0, weight=1)

        # Sous-Vue 2: Statistiques
        self.frame_stats = ctk.CTkFrame(self.main_container, corner_radius=10, fg_color="transparent")
        self.frame_stats.grid(row=0, column=0, sticky="nsew")
        self.frame_stats.grid_rowconfigure(1, weight=1)
        self.frame_stats.grid_columnconfigure(0, weight=1)

        # --- Définition de la vue Annuaire ---
        # Titre Principal
        self.titre_principal = ctk.CTkLabel(self.frame_annuaire, text="Annuaire des Stagiaires", 
                                            font=ctk.CTkFont(size=28, weight="bold"))
        self.titre_principal.grid(row=0, column=0, padx=0, pady=(0, 15), sticky="w")

        # --- Base du Tableau (Treeview classique stylisé car CTk n'a pas de tableau natif) ---
        self.table_frame = ctk.CTkFrame(self.frame_annuaire, corner_radius=10)
        self.table_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
        
        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("Treeview", 
                             background="#2b2b2b", foreground="white", rowheight=35, 
                             fieldbackground="#2b2b2b", font=('Segoe UI', 11), borderwidth=0)
        self.style.map('Treeview', background=[('selected', '#1f538d')])
        self.style.configure("Treeview.Heading", background="#333333", foreground="white", 
                             font=('Segoe UI', 12, 'bold'), relief="flat")
        self.style.map("Treeview.Heading", background=[('active', '#3e3e3e')])

        # Ajout des colonnes CEF et Classe
        self.table = ttk.Treeview(self.table_frame, columns=("cef", "nom", "niveau", "classe"), show="headings", style="Treeview")
        self.table.heading("cef", text="ID / CEF")
        self.table.heading("nom", text="Nom Complet")
        self.table.heading("niveau", text="Niveau")
        self.table.heading("classe", text="Classe / Filière")

        self.table.column("cef", anchor="center", width=120)
        self.table.column("nom", anchor="center", width=300)
        self.table.column("niveau", anchor="center", width=150)
        self.table.column("classe", anchor="center", width=180)
        
        self.scrollbar = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscroll=self.scrollbar.set)
        
        self.table.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        # --- Barre d'Actions (Footer) ---
        self.action_frame = ctk.CTkFrame(self.frame_annuaire, fg_color="transparent")
        self.action_frame.grid(row=2, column=0, sticky="ew")

        # Boutons modernisés
        self.btn_add = ctk.CTkButton(self.action_frame, text="➕ Ajouter", command=self.ajouter, 
                                     fg_color="#10b981", hover_color="#059669")
        self.btn_add.pack(side="left", padx=(0, 10))

        self.btn_edit = ctk.CTkButton(self.action_frame, text="✏️ Modifier", command=self.modifier, 
                                      fg_color="#f59e0b", hover_color="#d97706")
        self.btn_edit.pack(side="left", padx=10)

        self.btn_delete = ctk.CTkButton(self.action_frame, text="🗑️ Supprimer", command=self.supprimer, 
                                        fg_color="#ef4444", hover_color="#dc2626")
        self.btn_delete.pack(side="left", padx=10)

        self.btn_qr = ctk.CTkButton(self.action_frame, text="📱 Générer QR", command=self.qr,
                                    fg_color="#3b82f6", hover_color="#2563eb")
        self.btn_qr.pack(side="left", padx=10)

        self.btn_refresh = ctk.CTkButton(self.action_frame, text="🔄 Actualiser", command=self.charger_table,
                                         fg_color="transparent", border_width=1, text_color=("gray10", "gray90"))
        self.btn_refresh.pack(side="right")

        # Lancer le chargement
        self.charger_table()

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
        if new_appearance_mode == "Light":
            self.style.configure("Treeview", background="#ffffff", foreground="black", fieldbackground="#ffffff")
            self.style.configure("Treeview.Heading", background="#e0e0e0", foreground="black")
        else:
            self.style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b")
            self.style.configure("Treeview.Heading", background="#333333", foreground="white")

    def charger_table(self):
        self.frame_annuaire.tkraise() # Afficher la vue annuaire
        
        for row in self.table.get_children():
            self.table.delete(row)

        stagiaires = self.db.fetch_all("SELECT id, nom, niveau, classe FROM stagiaires")

        for s in stagiaires:
            cef = s.get("id", "N/A")
            nom = s.get("nom", "Inconnu")
            niveau = s.get("niveau", "Technicien Spécialisé")
            classe = s.get("classe", "Non Assigné")
            
            self.table.insert("", "end", values=(cef, nom, niveau, classe))

    def _ouvrir_formulaire(self, mode="ajouter", donnes_stagiaire=None):
        """Ouvre une fenêtre popup avec les nouveaux champs pour ajouter/modifier un stagiaire"""
        if donnes_stagiaire is None:
            donnes_stagiaire = {"cef": "", "nom": "", "niveau": "Technicien Spécialisé", "classe": ""}

        fenetre_form = ctk.CTkToplevel(self)
        fenetre_form.title("Ajouter un Stagiaire" if mode == "ajouter" else "Modifier le Stagiaire")
        fenetre_form.geometry("450x450")
        fenetre_form.resizable(False, False)
        
        # Rend la fenêtre modale (bloque la fenêtre principale)
        fenetre_form.grab_set()

        lbl_titre = ctk.CTkLabel(fenetre_form, text="Fiche Stagiaire", font=ctk.CTkFont(size=22, weight="bold"))
        lbl_titre.pack(pady=(20, 15))

        # --- Champ : CEF / ID ---
        frame_cef = ctk.CTkFrame(fenetre_form, fg_color="transparent")
        frame_cef.pack(fill="x", padx=40, pady=5)
        lbl_cef = ctk.CTkLabel(frame_cef, text="Identifiant / CEF :", width=120, anchor="w")
        lbl_cef.pack(side="left")
        entry_cef = ctk.CTkEntry(frame_cef, width=220, placeholder_text="Ex: CEF12345")
        entry_cef.pack(side="left", padx=5)
        if mode == "modifier":
            entry_cef.insert(0, donnes_stagiaire["cef"])
            # On empêche de modifier l'ID car il sert de clé souvent
            entry_cef.configure(state="disabled")

        # --- Champ : Nom Complet ---
        frame_nom = ctk.CTkFrame(fenetre_form, fg_color="transparent")
        frame_nom.pack(fill="x", padx=40, pady=5)
        lbl_nom = ctk.CTkLabel(frame_nom, text="Nom Complet :", width=120, anchor="w")
        lbl_nom.pack(side="left")
        entry_nom = ctk.CTkEntry(frame_nom, width=220, placeholder_text="Ex: Jean Dupont")
        entry_nom.pack(side="left", padx=5)
        if mode == "modifier":
            entry_nom.insert(0, donnes_stagiaire["nom"])

        # --- Champ : Niveau ---
        frame_niveau = ctk.CTkFrame(fenetre_form, fg_color="transparent")
        frame_niveau.pack(fill="x", padx=40, pady=5)
        lbl_niveau = ctk.CTkLabel(frame_niveau, text="Niveau :", width=120, anchor="w")
        lbl_niveau.pack(side="left")
        combo_niveau = ctk.CTkOptionMenu(frame_niveau, values=["Technicien Spécialisé", "Technicien", "Qualification", "Spécialisation"], width=220)
        combo_niveau.pack(side="left", padx=5)
        combo_niveau.set(donnes_stagiaire["niveau"])

        # --- Champ : Classe / Filière ---
        frame_classe = ctk.CTkFrame(fenetre_form, fg_color="transparent")
        frame_classe.pack(fill="x", padx=40, pady=5)
        lbl_classe = ctk.CTkLabel(frame_classe, text="Classe / Filière :", width=120, anchor="w")
        lbl_classe.pack(side="left")
        entry_classe = ctk.CTkEntry(frame_classe, width=220, placeholder_text="Ex: Dev Digital 101")
        entry_classe.pack(side="left", padx=5)
        if mode == "modifier":
            entry_classe.insert(0, donnes_stagiaire["classe"])

        def sauvegarder():
            cef = entry_cef.get().strip()
            nom = entry_nom.get().strip()
            niveau = combo_niveau.get()
            classe = entry_classe.get().strip()

            if not cef or not nom or not classe:
                messagebox.showerror("Erreur", "Veuillez remplir les champs CEF, Nom et Classe obligatoirement.", parent=fenetre_form)
                return

            if mode == "ajouter":
                # Vérifier si cet ID existe déjà dans SQLite
                existant = self.db.fetch_one("SELECT id FROM stagiaires WHERE id = ?", (cef,))
                if existant:
                    messagebox.showerror("Erreur", "Ce CEF / Identifiant existe déjà dans la base.", parent=fenetre_form)
                    return

                # Insertion via la base
                self.db.execute_query(
                    "INSERT INTO stagiaires (id, nom, niveau, classe) VALUES (?, ?, ?, ?)",
                    (cef, nom, niveau, classe)
                )

            else:
                # Mode modification via la base (L'ID ne change pas)
                self.db.execute_query(
                    "UPDATE stagiaires SET nom = ?, niveau = ?, classe = ? WHERE id = ?",
                    (nom, niveau, classe, donnes_stagiaire["cef"])
                )

            self.charger_table()
            fenetre_form.destroy()
            
            messagebox.showinfo("Succès", "L'opération a été enregistrée dans la base de données avec succès.")

        btn_frame = ctk.CTkFrame(fenetre_form, fg_color="transparent")
        btn_frame.pack(fill="x", padx=40, pady=(30, 10))
        
        btn_save = ctk.CTkButton(btn_frame, text="✅ Enregistrer", command=sauvegarder, width=150, fg_color="#10b981", hover_color="#059669")
        btn_save.pack(side="left")
        
        btn_cancel = ctk.CTkButton(btn_frame, text="❌ Annuler", command=fenetre_form.destroy, width=150, fg_color="transparent", border_width=1)
        btn_cancel.pack(side="right")

    def ajouter(self):
        self._ouvrir_formulaire(mode="ajouter", donnes_stagiaire=None)

    def modifier(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un stagiaire à modifier.")
            return

        item = self.table.item(selected)
        donnes = {
            "cef": str(item["values"][0]),
            "nom": str(item["values"][1]),
            "niveau": str(item["values"][2]),
            "classe": str(item["values"][3])
        }

        self._ouvrir_formulaire(mode="modifier", donnes_stagiaire=donnes)

    def supprimer(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un stagiaire à supprimer.")
            return

        item = self.table.item(selected)
        id_stagiaire = str(item["values"][0])
        nom_stagiaire = str(item["values"][1])

        confirm = messagebox.askyesno("Confirmation", f"Êtes-vous sûr de vouloir supprimer '{nom_stagiaire}' ? (Cette action supprimera également ses données d'absences associées).")
        if confirm:
            # On supprime d'abord les absences liées puis le stagiaire pour garder la cohérence 
            # (ou utiliser CASCADE si configuré côté sqlite)
            self.db.execute_query("DELETE FROM absences WHERE stagiaire_id = ?", (id_stagiaire,))
            self.db.execute_query("DELETE FROM stagiaires WHERE id = ?", (id_stagiaire,))
            
            self.charger_table()

    def qr(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un stagiaire pour générer un QR.")
            return

        item = self.table.item(selected)
        id_stagiaire = str(item["values"][0])
        nom_stagiaire = str(item["values"][1])
        
        import services.qr_generator as qr_gen
        import os
        try:
            chemin = self.admin_actuel.generer_qr(qr_gen, id_stagiaire)
            
            # Ouvrir l'image automatiquement (Fonctionne sous Windows)
            if os.name == 'nt':
                os.startfile(os.path.abspath(chemin))
                
            messagebox.showinfo("QR Code Généré", f"QR Code de {nom_stagiaire} généré avec succès :\n\n📁 {chemin}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de générer le QR Code : {e}")

    def afficher_statistiques(self):
        """
        Construit et affiche la vue des statistiques avec les graphiques Matplotlib.
        """
        self.frame_stats.tkraise()
        
        # Effacer les anciens graphiques si on réouvre l'onglet
        for widget in self.frame_stats.winfo_children():
            widget.destroy()

        titre_stats = ctk.CTkLabel(self.frame_stats, text="Tableau de Bord Analytique", font=ctk.CTkFont(size=28, weight="bold"))
        titre_stats.grid(row=0, column=0, pady=(0, 20), sticky="w")

        # Container des Graphiques
        graphs_container = ctk.CTkFrame(self.frame_stats, fg_color="transparent")
        graphs_container.grid(row=1, column=0, sticky="nsew")
        graphs_container.grid_columnconfigure((0, 1), weight=1)
        graphs_container.grid_rowconfigure(0, weight=1)

        # Configuration Styling Matplotlib pour coller au Dark Mode
        plt.style.use('dark_background')
        fig_bg = '#2b2b2b'

        # --- Graphique 1 : Camembert des Absences par Niveau ---
        data_niveaux = self.absence_manager.get_absences_by_niveau()
        
        fig1, ax1 = plt.subplots(figsize=(5, 4), facecolor=fig_bg)
        if data_niveaux:
            labels = list(data_niveaux.keys())
            sizes = list(data_niveaux.values())
            # Couleurs modernes
            colors = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6']
            ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors)
            ax1.set_title("Répartition des Absences par Niveau", color="white", fontweight='bold', pad=20)
        else:
            ax1.text(0.5, 0.5, "Aucune donnée disponible", ha='center', va='center', color='gray')
            ax1.axis('off')

        canvas1 = FigureCanvasTkAgg(fig1, master=graphs_container)
        canvas1.draw()
        canvas1.get_tk_widget().grid(row=0, column=0, padx=10, sticky="nsew")

        # --- Graphique 2 : Bar Chart des Classes les plus absentes ---
        data_classes = self.absence_manager.get_top_absent_classes(limit=5)
        
        fig2, ax2 = plt.subplots(figsize=(6, 4), facecolor=fig_bg)
        if data_classes:
            classes = list(data_classes.keys())
            absences = list(data_classes.values())
            # Bar chart horizontal
            bars = ax2.barh(classes, absences, color='#3b82f6')
            ax2.set_xlabel("Nombre Total d'Absences", color="white")
            ax2.set_title("Top 5 Classes (Taux d'Absentéisme)", color="white", fontweight='bold', pad=20)
            ax2.invert_yaxis()  # La classe avec le plus d'absences en haut
            ax2.tick_params(colors='white')
            # Ajout des valeurs sur les barres
            for bar in bars:
                width = bar.get_width()
                ax2.annotate(f"{int(width)}", xy=(width, bar.get_y() + bar.get_height() / 2),
                             xytext=(3, 0), textcoords="offset points", ha='left', va='center', color='white')
        else:
            ax2.text(0.5, 0.5, "Aucune donnée disponible", ha='center', va='center', color='gray')
            ax2.axis('off')
            
        fig2.tight_layout()

        canvas2 = FigureCanvasTkAgg(fig2, master=graphs_container)
        canvas2.draw()
        canvas2.get_tk_widget().grid(row=0, column=1, padx=10, sticky="nsew")

    def afficher_rapports(self):
        """
        Ouvre une fenêtre pour choisir le format d'exportation du rapport d'absences.
        """
        fenetre_export = ctk.CTkToplevel(self)
        fenetre_export.title("Générer un Rapport")
        fenetre_export.geometry("350x250")
        fenetre_export.resizable(False, False)
        fenetre_export.transient(self)
        fenetre_export.grab_set()

        lbltitre = ctk.CTkLabel(fenetre_export, text="Choisissez le format d'exportation", font=ctk.CTkFont(size=16, weight="bold"))
        lbltitre.pack(pady=(20, 20))

        def _exporter_excel():
            data = self.absence_manager.generer_rapport()
            filepath = filedialog.asksaveasfilename(
                parent=fenetre_export,
                defaultextension=".csv",
                filetypes=[("Fichiers CSV (Excel)", "*.csv"), ("Tous les fichiers", "*.*")],
                title="Enregistrer le fichier Excel (CSV)"
            )
            if filepath:
                try:
                    ReportGenerator.export_to_csv(data, filepath)
                    messagebox.showinfo("Succès", f"Rapport Excel généré avec succès :\n{filepath}", parent=fenetre_export)
                    fenetre_export.destroy()
                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de la génération Excel: {e}", parent=fenetre_export)

        def _exporter_pdf():
            data = self.absence_manager.generer_rapport()
            filepath = filedialog.asksaveasfilename(
                parent=fenetre_export,
                defaultextension=".pdf",
                filetypes=[("Fichiers PDF", "*.pdf"), ("Tous les fichiers", "*.*")],
                title="Enregistrer le fichier PDF"
            )
            if filepath:
                try:
                    ReportGenerator.export_to_pdf(data, filepath)
                    messagebox.showinfo("Succès", f"Rapport PDF généré avec succès :\n{filepath}", parent=fenetre_export)
                    fenetre_export.destroy()
                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de la génération PDF (avez-vous installé fpdf2?) : {e}", parent=fenetre_export)

        btn_excel = ctk.CTkButton(fenetre_export, text="📊 Exporter en Excel (CSV)", height=40,
                                       command=_exporter_excel, fg_color="#10b981", hover_color="#059669")
        btn_excel.pack(pady=10, padx=40, fill="x")
        
        btn_pdf = ctk.CTkButton(fenetre_export, text="📄 Exporter en PDF", height=40,
                                       command=_exporter_pdf, fg_color="#ef4444", hover_color="#dc2626")
        btn_pdf.pack(pady=10, padx=40, fill="x")

    def se_deconnecter(self):
        self.destroy()
        if self.master:
            self.master.deiconify()
            self.master.entry_pwd.delete(0, 'end')

    def run(self):
        self.lift()
        self.focus_force()



