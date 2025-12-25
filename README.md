# 👤 Face-Recognition-System (Deep Learning & Computer Vision)

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-orange.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-Library-green.svg)

## 📋 Présentation
Ce projet est un système de reconnaissance faciale intelligent combinant la puissance de **TensorFlow** pour l'analyse biométrique et **OpenCV** pour le traitement d'images en temps réel.

## 🧠 Architecture Technique
- **Extraction de caractéristiques** : Modèles Deep Learning via **TensorFlow**.
- **Traitement d'image** : Détection de visages par Haarcascades via **OpenCV**.
- **Entraînement** : Script `trainer.py` optimisé pour la reconnaissance.

## 🚀 Fonctionnalités
- **Capture de données** (`dataset_creator.py`) : Enregistrement et prétraitement des visages.
- **Entraînement IA** (`trainer.py`) : Création du modèle basé sur TensorFlow.
- **Identification en temps réel** (`recognizer.py`) : Reconnaissance avec score de confiance.

> ⚠️ **Note sur la confidentialité** : Le dossier `dataset` (contenant les images sources) est exclu de ce dépôt pour protéger la vie privée. Vous devez générer votre propre dataset pour utiliser le système.

## 🛠️ Installation
```bash
pip install tensorflow opencv-python numpy
