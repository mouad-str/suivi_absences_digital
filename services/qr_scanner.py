import cv2
from pyzbar.pyzbar import decode
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk

class QRScanner:
    """
    Module interface pour scanner un QR code via la webcam et 
    déclencher un callback une fois le code reconnu.
    """

    def __init__(self, parent_window, on_scan_callback):
        self.parent = parent_window
        self.on_scan = on_scan_callback
        self.camera_active = False
        self.cap = None

    def start_scanner(self):
        """Ouvre une fenêtre modale affichant le flux de la webcam."""
        self.scan_window = tk.Toplevel(self.parent)
        self.scan_window.title("Scanner QR Code - Présences")
        self.scan_window.geometry("640x520")
        self.scan_window.resizable(False, False)
        
        # Rendre modale
        self.scan_window.transient(self.parent)
        self.scan_window.grab_set()

        self.video_label = tk.Label(self.scan_window)
        self.video_label.pack(pady=10)

        btn_close = tk.Button(self.scan_window, text="Quitter le Scanner", command=self.stop_scanner, bg="#ef4444", fg="white", font=("Segoe UI", 12))
        btn_close.pack(pady=10)

        # Initialisation de la caméra
        self.cap = cv2.VideoCapture(0)
        
        # Redirection si pas de webcam
        if not self.cap.isOpened():
            messagebox.showerror("Erreur Webcam", "Impossible de trouver ou d'ouvrir une webcam.", parent=self.scan_window)
            self.stop_scanner()
            return
            
        self.camera_active = True
        self.scan_window.protocol("WM_DELETE_WINDOW", self.stop_scanner)
        self._update_frame()

    def _update_frame(self):
        if not self.camera_active or self.cap is None:
            return

        ret, frame = self.cap.read()
        if ret:
            # Traitement OpenCV -> Lecture QR
            decoded_objects = decode(frame)
            for obj in decoded_objects:
                qr_data = obj.data.decode('utf-8')
                
                # S'assurer que c'est un QR "Stagiaire"
                if "stagiaire:" in qr_data:
                    # Dessiner un rectangle vert (optionnel, visible un court instant)
                    (x, y, w, h) = obj.rect
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    
                    stagiaire_id = qr_data.split(":")[1]
                    self.stop_scanner()
                    self.on_scan(stagiaire_id)
                    return # Arrêt de la boucle
            
            # Conversion OpenCV BGR -> PIL RGB -> ImageTk
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            
        if self.camera_active:
             self.scan_window.after(30, self._update_frame) # ~30 FPS

    def stop_scanner(self):
        """Ferme proprement la caméra et la fenêtre."""
        self.camera_active = False
        if self.cap:
            self.cap.release()
            self.cap = None
        
        if hasattr(self, 'scan_window') and self.scan_window.winfo_exists():
            self.scan_window.destroy()
