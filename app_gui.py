import tkinter as tk
from tkinter import messagebox
import os
import subprocess
import sys
# Nécessaire pour l'arrondi et le support GIF
from PIL import Image, ImageTk, ImageDraw 


# =================================================================
# --- CONFIGURATION ET STYLE ---
# =================================================================

# --- Interpréteur Python Conda ---
# REMPLACEZ CE CHEMIN PAR VOTRE CHEMIN EXÉCUTABLE PYTHON CONDA
PYTHON_EXECUTABLE = r"C:\Users\Ruben\miniconda3\envs\face_rec_stable\python.exe"

# --- Chemins des Scripts ---
CHEMIN_PROJET = os.path.dirname(os.path.abspath(__file__)) 

# --- CORRECTION DU RÉPERTOIRE DE TRAVAIL ---
try:
    # Tente de se placer dans le dossier du projet pour la recherche des icônes
    os.chdir(CHEMIN_PROJET)
    print(f"INFO: Répertoire de travail défini sur : {CHEMIN_PROJET}") 
except Exception as e:
    print(f"ERREUR: Échec du changement de répertoire de travail : {e}")

# Chemins absolus des scripts
CHEMIN_CREATOR = os.path.join(CHEMIN_PROJET, 'dataset_creator.py')
CHEMIN_TRAINER = os.path.join(CHEMIN_PROJET, 'trainer.py')
CHEMIN_RECOGNIZER = os.path.join(CHEMIN_PROJET, 'recognizer.py')

# --- Variables de Style ---
TAILLE_ICONE = (40, 40) 
TAILLE_LOGO_ACCUEIL = (120, 120) 
TAILLE_LOGO_CHOIX = (60, 60) 
RAYON_ARRONDI = 15 
FONT_TITRE = ("Helvetica", 24, "bold") 
FONT_LABEL = ("Helvetica", 12) 
FONT_BOUTON = ("Helvetica", 14, "bold") 
FONT_LIEN = ("Helvetica", 10, "underline")

# --- Variables Globales pour l'Animation GIF ---
LOGO_STATES = [] 
ANIMATION_DELAY_MS = 100 


# --- FONCTION POUR ARRONDIR LES COINS D'UNE IMAGE ---
def round_corners(img, radius):
    """Crée un masque pour arrondir les coins de l'image (nécessite PIL/Pillow)."""
    circle = Image.new('L', (radius * 2, radius * 2), 0)
    draw = ImageDraw.Draw(circle)
    draw.ellipse((0, 0, radius * 2, radius * 2), fill=255)
    
    alpha = Image.new('L', img.size, 255)
    w, h = img.size
    
    alpha.paste(circle.crop((0, 0, radius, radius)), (0, 0))
    alpha.paste(circle.crop((0, radius, radius, radius * 2)), (0, h - radius))
    alpha.paste(circle.crop((radius, 0, radius * 2, radius)), (w - radius, 0))
    alpha.paste(circle.crop((radius, radius, radius * 2, radius * 2)), (w - radius, h - radius))
    
    img.putalpha(alpha)
    return img


# =================================================================
# --- FONCTION D'ANIMATION GIF ---
# =================================================================

def load_gif_frames(gif_path, target_size):
    """Charge toutes les frames d'un GIF, les redimensionne et les arrondit."""
    global ANIMATION_DELAY_MS
    frames = []
    
    try:
        img = Image.open(gif_path)
        
        while True:
            try:
                delay = img.info['duration']
            except:
                delay = ANIMATION_DELAY_MS 
            
            ANIMATION_DELAY_MS = delay 

            frame_resized = img.copy().resize(target_size)
            frame_rounded = round_corners(frame_resized.convert("RGBA"), RAYON_ARRONDI * 2)
            frames.append(ImageTk.PhotoImage(frame_rounded))
            
            img.seek(img.tell() + 1)
            
    except EOFError:
        pass
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"ERREUR DANS load_gif_frames : {e}")
        return []

    return frames

def animate_logo(logo_widget):
    """Parcourt les frames du GIF pour créer l'animation."""
    global LOGO_STATES
    
    num_frames = len(LOGO_STATES)
    if num_frames == 0:
        return

    current_index = logo_widget.current_state_index
    next_index = (current_index + 1) % num_frames
    
    logo_widget.config(image=LOGO_STATES[next_index])
    
    logo_widget.current_state_index = next_index
    
    logo_widget.after(ANIMATION_DELAY_MS, lambda: animate_logo(logo_widget))


# =================================================================
# --- FONCTIONS DE GESTION ---
# =================================================================

def demarrer_reconnaissance():
    """Lance le système de reconnaissance en temps réel (recognizer.py)."""
    try:
        messagebox.showinfo("Reconnaissance", "Lancement du module de reconnaissance. La fenêtre OpenCV va s'ouvrir.")
        subprocess.call([PYTHON_EXECUTABLE, CHEMIN_RECOGNIZER])
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur lors du lancement de la reconnaissance: {e}")

def entrainer_modele():
    """Lance l'entraînement du modèle LBPH en exécutant trainer.py."""
    confirmation = messagebox.askyesno("Entraînement", "L'entraînement peut prendre du temps. Confirmer ?")
    
    if confirmation:
        messagebox.showinfo("Entraînement", "Démarrage de l'entraînement...\nL'application sera non réactive pendant le traitement.")
        
        try:
            subprocess.call([PYTHON_EXECUTABLE, CHEMIN_TRAINER])
            messagebox.showinfo("Succès", "Modèle entraîné avec succès ! Redémarrez la reconnaissance pour utiliser les nouvelles données.")
        except Exception as e:
            messagebox.showerror("Erreur d'Entraînement", f"L'entraînement a échoué. Consultez le terminal: {e}")

def admin_inscrire(id_entry_widget, nom_entry_widget):
    """Fonction d'inscription appelée depuis le cadre 'Choix'."""
    try:
        nouvel_id = id_entry_widget.get()
        nouveau_nom = nom_entry_widget.get().strip()

        if not nouvel_id.isdigit() or int(nouvel_id) <= 0 or not nouveau_nom:
            messagebox.showerror("Erreur", "Veuillez entrer un ID valide (numérique) et un nom.")
            return

        messagebox.showinfo("Capture Démarrée", f"Prêt à capturer pour l'ID {nouvel_id} ({nouveau_nom}).\nSuivez les instructions dans la fenêtre OpenCV.")
        # Passe l'ID comme argument au script dataset_creator
        subprocess.call([PYTHON_EXECUTABLE, CHEMIN_CREATOR, nouvel_id])
        messagebox.showinfo("Succès", f"Capture terminée pour {nouveau_nom}. N'oubliez pas d'ENTRAÎNER le modèle!")
    except Exception as e:
        messagebox.showerror("Erreur", f"Échec de l'inscription: {e}")


# =================================================================
# --- CONTRÔLE DE LA NAVIGATION ---
# =================================================================
def show_frame(frame):
    """Affiche le cadre (Frame) spécifié et masque les autres."""
    frame.tkraise()

# =================================================================
# --- INTERFACE UTILISATEUR (TKINTER) ---
# =================================================================
root = tk.Tk()
root.title("Système de Reconnaissance Faciale")
root.geometry("450x550") 
root.configure(bg="#f0f0f0") 

root.columnconfigure(0, weight=1) 
root.rowconfigure(0, weight=1) 

# --- CHARGEMENT DES LOGOS ET ICÔNES (AVEC SUPPORT GIF/JPG) ---
try:
    # --- Chargement du GIF animé pour l'accueil ---
    gif_path = os.path.join(CHEMIN_PROJET, 'icon_capture.gif') 
    LOGO_STATES = load_gif_frames(gif_path, TAILLE_LOGO_ACCUEIL)
    
    # --- Chargement des icônes statiques (fallback) ---
    static_icon_path_jpg = os.path.join(CHEMIN_PROJET, 'icon_capture.jpg')
    static_icon_path_png = os.path.join(CHEMIN_PROJET, 'icon_capture.png')
    
    logo_choix_img_pil = None
    
    if LOGO_STATES:
        logo_choix_img_pil = Image.open(gif_path).resize(TAILLE_LOGO_CHOIX)
    elif os.path.exists(static_icon_path_jpg):
        logo_choix_img_pil = Image.open(static_icon_path_jpg).resize(TAILLE_LOGO_CHOIX)
    elif os.path.exists(static_icon_path_png):
        logo_choix_img_pil = Image.open(static_icon_path_png).resize(TAILLE_LOGO_CHOIX)
    
    
    if logo_choix_img_pil:
        logo_choix_img = ImageTk.PhotoImage(round_corners(logo_choix_img_pil.convert("RGBA"), RAYON_ARRONDI))
    else:
        logo_choix_img = None

    # Icônes de bouton
    img_run_orig = Image.open(os.path.join(CHEMIN_PROJET, 'icon_run.png')).resize(TAILLE_ICONE)
    btn_run_img = ImageTk.PhotoImage(round_corners(img_run_orig.convert("RGBA"), RAYON_ARRONDI))
    
    img_train_orig = Image.open(os.path.join(CHEMIN_PROJET, 'icon_train.png')).resize(TAILLE_ICONE)
    btn_train_img = ImageTk.PhotoImage(round_corners(img_train_orig.convert("RGBA"), RAYON_ARRONDI))

except FileNotFoundError:
    messagebox.showwarning("Icônes Manquantes", "Impossible de charger les fichiers d'icônes. Assurez-vous d'avoir 'icon_capture.gif' (ou .jpg/.png), 'icon_run.png' et 'icon_train.png' dans le dossier du projet.")
    logo_choix_img = btn_run_img = btn_train_img = None
except Exception as e:
    messagebox.showerror("Erreur CRITIQUE de chargement", f"Erreur lors du chargement des ressources (PIL/Pillow ou Tkinter manquant ?): {e}")
    logo_choix_img = btn_run_img = btn_train_img = None


# --- Création des conteneurs ---
container = tk.Frame(root, bg="#f0f0f0")
container.grid(row=0, column=0, sticky="nsew") 
container.columnconfigure(0, weight=1)
container.rowconfigure(0, weight=1)

frame_accueil = tk.Frame(container, bg="#ffffff", padx=20, pady=20)
frame_choix = tk.Frame(container, bg="#ffffff", padx=20, pady=20)

for frame in (frame_accueil, frame_choix):
    frame.grid(row=0, column=0, sticky="nsew") 
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1) 


# =================================================================
# --- PAGE D'ACCUEIL ---
# =================================================================
accueil_content = tk.Frame(frame_accueil, bg="#ffffff", padx=20, pady=20, bd=2, relief="groove")
accueil_content.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
accueil_content.columnconfigure(0, weight=1)

accueil_content.rowconfigure(4, weight=1) 

logo_label = tk.Label(accueil_content, bg="#ffffff")
logo_label.grid(row=0, column=0, pady=(20, 10))

if LOGO_STATES: 
    logo_label.current_state_index = 0
    logo_label.config(image=LOGO_STATES[0]) 
    animate_logo(logo_label) 
else:
    tk.Label(accueil_content, text="LOGO STATIQUE (Erreur Chargement GIF)", fg="red", bg="#ffffff").grid(row=0, column=0, pady=(20, 10))


tk.Label(accueil_content, 
         text="Bienvenue dans notre système", 
         font=("Helvetica", 22, "bold"), 
         bg="#ffffff", fg="#333333").grid(row=1, column=0, pady=5)

tk.Label(accueil_content, 
         text="de Reconnaissance Faciale", 
         font=("Helvetica", 18), 
         bg="#ffffff", fg="#666666").grid(row=2, column=0, pady=(0, 40))

btn_demarrer_accueil = tk.Button(accueil_content, 
                                 text="DÉMARRER", 
                                 command=lambda: show_frame(frame_choix), 
                                 bg="#28A745", fg="white", 
                                 font=FONT_BOUTON, 
                                 padx=15, pady=10,
                                 relief=tk.RAISED, bd=3)
btn_demarrer_accueil.grid(row=3, column=0, pady=(10, 30), sticky="ew")

tk.Label(accueil_content, text="", bg="#ffffff").grid(row=4, column=0, sticky="nsew")


# =================================================================
# --- PAGE DE CHOIX ---
# =================================================================
choix_content = tk.Frame(frame_choix, bg="#f5f5f5", padx=20, pady=20, bd=2, relief="groove")
choix_content.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
choix_content.columnconfigure(0, weight=1)
choix_content.rowconfigure(6, weight=1) 

tk.Label(choix_content, image=logo_choix_img, bg="#f5f5f5").grid(row=0, column=0, pady=(10, 5))

tk.Label(choix_content, 
         text="Êtes-vous déjà un utilisateur enregistré ?", 
         font=("Helvetica", 16, "bold"), 
         bg="#f5f5f5", fg="#333333").grid(row=1, column=0, pady=(10, 5))

tk.Label(choix_content, 
         text="Si OUI, lancez l'analyse. Si NON, enregistrez-vous ci-dessous.", 
         font=("Helvetica", 11), 
         bg="#f5f5f5", fg="#666666").grid(row=2, column=0, pady=(0, 20))

# --- OPTION 1 : LANCER L'ANALYSE ---
btn_analyse = tk.Button(choix_content, 
                        text="1. DÉMARRER LA RECONNAISSANCE EN TEMPS RÉEL", 
                        command=demarrer_reconnaissance, 
                        bg="#007BFF", fg="white", 
                        font=FONT_BOUTON, 
                        image=btn_run_img, compound=tk.LEFT, 
                        padx=15, pady=10, relief=tk.RAISED, bd=3)
btn_analyse.grid(row=3, column=0, pady=(5, 25), sticky="ew")

# --- OPTION 2 : ENREGISTREMENT ---
frame_inscription = tk.LabelFrame(choix_content, text="2. Nouvel Enregistrement", padx=15, pady=15, bd=2, font=FONT_LABEL)
frame_inscription.grid(row=4, column=0, pady=(10, 10), sticky="ew")
frame_inscription.columnconfigure(1, weight=1)

tk.Label(frame_inscription, text="ID Unique:", font=FONT_LABEL).grid(row=0, column=0, padx=5, pady=5, sticky="w")
id_entry = tk.Entry(frame_inscription, width=5, font=FONT_LABEL)
id_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

tk.Label(frame_inscription, text="Nom/Prénom:", font=FONT_LABEL).grid(row=1, column=0, padx=5, pady=5, sticky="w")
nom_entry = tk.Entry(frame_inscription, width=20, font=FONT_LABEL)
nom_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

btn_capture = tk.Button(frame_inscription, 
                        text="LANCER LA CAPTURE DE VISAGES", 
                        command=lambda: admin_inscrire(id_entry, nom_entry), 
                        bg="#FFC107", fg="#333333", 
                        font=FONT_BOUTON)
btn_capture.grid(row=2, column=0, columnspan=2, pady=10, sticky="ew")

# --- LIEN ENTRAÎNEMENT ---
btn_train = tk.Button(choix_content, 
                      text="Entraîner le Modèle après la Capture (Admin)", 
                      command=entrainer_modele,
                      bg="#f5f5f5", fg="#666666", 
                      font=FONT_LIEN, 
                      relief=tk.FLAT)
btn_train.grid(row=5, column=0, pady=(10, 0))

tk.Label(choix_content, text="", bg="#f5f5f5").grid(row=6, column=0, sticky="nsew")

show_frame(frame_accueil)
root.mainloop()