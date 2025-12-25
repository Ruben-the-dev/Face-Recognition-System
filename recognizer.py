import cv2
import numpy as np
import os
import sys

# --- CONFIGURATION ---
CHEMIN_PROJET = os.path.dirname(os.path.abspath(__file__))
trainer_path = os.path.join(CHEMIN_PROJET, 'trainer', 'trainer.yml')
cascade_path = os.path.join(CHEMIN_PROJET, 'haarcascade_frontalface_default.xml')

# Charger le modèle et le classificateur
face_detector = cv2.CascadeClassifier(cascade_path)
recognizer = cv2.face.LBPHFaceRecognizer_create()

try:
    recognizer.read(trainer_path)
except Exception as e:
    print(f"\n[ERREUR] Impossible de charger le fichier trainer.yml : {e}")
    print("[INFO] Veuillez exécuter le module d'entraînement (trainer.py) avant de lancer la reconnaissance.")
    sys.exit(1)

# Fonction pour obtenir le nom à partir de l'ID (Dictionnaire d'utilisateurs)
def get_profile(id):
    # ADAPTEZ CE DICTIONNAIRE À VOS UTILISATEURS ENREGISTRÉS
    profile = {
        1: "Ruben",
        2: "Rosette",
        3: "Etrange",
        4: "Ngasa",
    }
    return profile.get(id, "Inconnu")

# -------------------------------------------------------------------
# --- CORRECTION CRITIQUE DE LA CAMÉRA (Décommenter l'option qui fonctionne) ---
# -------------------------------------------------------------------

# OPTION 1 (RECOMMANDÉE): Utiliser l'index 0 ou 1 avec l'API DSHOW (rapide au démarrage)
# Essayez 0, puis 1, puis 2 si le démarrage est lent ou échoue.
cam = cv2.VideoCapture(0 + cv2.CAP_DSHOW)

# OPTION 2: Utiliser l'API par défaut
# cam = cv2.VideoCapture(0)

# -------------------------------------------------------------------

cam.set(3, 640) # Largeur
cam.set(4, 480) # Hauteur

CONFIDENCE_THRESHOLD = 100 

print("\n[INFO] Système de Reconnaissance Actif. Appuyez sur ESC pour quitter.")

while True:
    ret, img = cam.read()
    if not ret:
        print("[ERREUR] Impossible de lire le flux de la caméra.")
        break
        
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_detector.detectMultiScale(
        gray, 
        scaleFactor=1.2, 
        minNeighbors=5, 
        minSize=(100, 100)
    )

    for (x,y,w,h) in faces:
        cv2.rectangle(img, (x,y), (x+w,y+h), (0,255,0), 2)
        
        # Reconnaissance
        id, confidence = recognizer.predict(gray[y:y+h,x:x+w])

        if (confidence < CONFIDENCE_THRESHOLD):
            name = get_profile(id)
            confidence_text = f"  Confiance: {round(100 - confidence)}%"
            color = (0, 255, 0) # Vert
        else:
            id = 0
            name = "Inconnu"
            confidence_text = f"  Distance: {round(confidence)}"
            color = (0, 0, 255) # Rouge
        
        cv2.putText(img, str(name), (x+5,y-5), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(img, str(confidence_text), (x+5,y+h-5), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 1)

    cv2.imshow('Systeme de Reconnaissance Faciale', img) 

    # Pas de waitKey long ici, car la reconnaissance doit être rapide
    k = cv2.waitKey(10) & 0xff 
    if k == 27:
        break

print("\n[INFO] Sortie du programme.")
cam.release()
cv2.destroyAllWindows()
sys.exit(0)