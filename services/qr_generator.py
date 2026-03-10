import qrcode
import os

def generer_qr(stagiaire_id):
    os.makedirs("qrcodes", exist_ok=True)
    data = f"stagiaire:{stagiaire_id}"

    img = qrcode.make(data)

    chemin = f"qrcodes/{stagiaire_id}.png"

    img.save(chemin)

    return chemin