import cv2
import numpy as np
from PIL import Image
import os

# --- Configuration ---
dataset_path = 'dataset'
trainer_dir = 'trainer'
haar_path = 'haarcascade_frontalface_default.xml'

if not os.path.exists(trainer_dir):
    os.makedirs(trainer_dir)

face_cascade = cv2.CascadeClassifier(haar_path) 
recognizer = cv2.face.LBPHFaceRecognizer_create() # L'algorithme d'apprentissage

# Fonction pour charger les images et les étiquettes
def get_images_and_labels(path, detector):
    image_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.jpg')]     
    face_samples=[]
    ids = []

    for image_path in image_paths:
        try:
            PIL_img = Image.open(image_path).convert('L') # Convertir en niveaux de gris (via Pillow)
            img_numpy = np.array(PIL_img,'uint8')
            face_id = int(os.path.split(image_path)[-1].split(".")[1])

            faces = detector.detectMultiScale(img_numpy)

            for (x,y,w,h) in faces:
                face_samples.append(img_numpy[y:y+h,x:x+w])
                ids.append(face_id)
        except Exception as e:
            continue # Ignorer les images qui ne peuvent être lues

    return face_samples, ids

print ("\n [INFO] Démarrage de l'entraînement du modèle. Cela peut prendre quelques secondes...")

# --- Entraînement ---
faces, ids = get_images_and_labels(dataset_path, face_cascade)
recognizer.train(faces, np.array(ids))

# --- Sauvegarde ---
recognizer.write(f'{trainer_dir}/trainer.yml')  

print(f"\n [INFO] Entraînement terminé. {len(np.unique(ids))} identités uniques entraînées.")