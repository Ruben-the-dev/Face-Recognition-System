import cv2
import os
import sys

# Vérifie si l'ID a été passé en argument
if len(sys.argv) < 2:
    print("ERREUR: Veuillez fournir un ID d'utilisateur comme argument (Ex: python dataset_creator.py 1)")
    sys.exit(1)

face_id = sys.argv[1] 

# --- CONFIGURATION ---
CHEMIN_PROJET = os.path.dirname(os.path.abspath(__file__))
cascade_path = os.path.join(CHEMIN_PROJET, 'haarcascade_frontalface_default.xml')
dataset_path = os.path.join(CHEMIN_PROJET, 'dataset')

if not os.path.exists(dataset_path):
    os.makedirs(dataset_path)

face_detector = cv2.CascadeClassifier(cascade_path)

# --- Initialisation de la Caméra ---
# REMARQUE : Décommentez l'option qui fonctionne pour vous (index 0 ou 1)
cam = cv2.VideoCapture(0 + cv2.CAP_DSHOW) # Option DSHOW (Rapide)
# cam = cv2.VideoCapture(0)               # Option par défaut (Si DSHOW échoue)

cam.set(3, 640) 
cam.set(4, 480) 

print("\n[INFO] Démarrage de la capture de visages...")
print("[INFO] Regardez la caméra et bougez légèrement votre tête.")

# NOUVEAU: Liste pour stocker les images en mémoire (BUFFER)
faces_buffer = [] 
count = 0        # Compteur des images ENREGISTRÉES dans la mémoire tampon
skip_frames = 5  # Nombre de frames à ignorer entre chaque capture (pour avoir de la variété)
current_frame_count = 0 

while True:
    ret, img = cam.read()
    if not ret:
        print("[ERREUR] Impossible de lire le flux de la caméra.")
        break
        
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_detector.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    for (x,y,w,h) in faces:
        cv2.rectangle(img, (x,y), (x+w,y+h), (255,0,0), 2)
        
        current_frame_count += 1
        
        # --- STRATÉGIE CRITIQUE DE VITESSE (Stockage en Mémoire) ---
        if current_frame_count % skip_frames == 0:
            if count < 30:
                # Stocker l'image du visage dans la mémoire tampon (très rapide)
                faces_buffer.append(gray[y:y+h,x:x+w])
                count += 1
                
                # Afficher le statut de capture
                cv2.putText(img, f"Capture: {count}/30", (x, y+h+30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.imshow('Image Capturer', img)

    # Revenir à waitKey(1) ou (30) car il n'y a plus de sauvegarde sur disque dans la boucle
    k = cv2.waitKey(1) & 0xff 
    if k == 27: # Appuyez sur 'ESC'
        break
    elif count >= 30: # Arrêt après 30 images capturées
         break

# Nettoyage de la caméra
print("\n[INFO] Capture en mémoire terminée. Démarrage de la sauvegarde sur disque...")
cam.release()
cv2.destroyAllWindows()


# ==========================================================
# --- ÉTAPE 2 : SAUVEGARDE DE LA MÉMOIRE TAMPON (HORS BOUCLE) ---
# ==========================================================

if faces_buffer:
    print(f"[INFO] Sauvegarde de {len(faces_buffer)} images...")
    for i, face_image in enumerate(faces_buffer):
        file_name = f"User.{face_id}.{i+1}.jpg"
        # Cette boucle est la seule à appeler cv2.imwrite, assurant la rapidité de la capture.
        cv2.imwrite(os.path.join(dataset_path, file_name), face_image)
    print("[INFO] Sauvegarde sur disque terminée avec succès.")
else:
    print("[INFO] Aucune image de visage capturée.")

sys.exit(0)