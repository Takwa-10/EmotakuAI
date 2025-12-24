# EmotakuAI 🎯

![Logo](./assets/logo.png)  
*Analyse d'émotions par intelligence artificielle en temps réel ou via images.*

---

## Table des matières

- [Description](#description)  
- [Fonctionnalités](#fonctionnalités)  
- [Capture d'écran](#capture-décran)  
- [Installation](#installation)  
- [Utilisation](#utilisation)  
- [Améliorations futures](#améliorations-futures)  
- [Technologies utilisées](#technologies-utilisées)  
- [Licence](#licence)  

---

## Description

EmotakuAI est une application web interactive qui analyse les émotions à partir d'images ou directement via la webcam . Le projet utilise l'intelligence artificielle pour détecter les émotions dominantes et fournir des résumés et conseils personnalisés à l'utilisateur.  

Cette application est conçue pour être moderne, intuitive et sécurisée, avec un design responsive et une interface fluide.

---

## Fonctionnalités

  
-  Analyse à partir d’une image téléchargée ou webcam .  
-  Résumé complet des émotions avec pourcentage de confiance.  
-  Conseils personnalisés basés sur l’émotion détectée.  
-  Lecture vocale des résultats.  
- Historique des analyses.   

---

## Capture d'écran
### landing page 
![welcome](./assets/dashboard.png)
![fonctionnalités](./assets/accueil.png)
![A propos](./assets/apropos.png)

### Résultats

![résultat](./assets/Resultat.png)

### Analyse via Webcam

![Webcam Analyse](./assets/analyse.png)

### Historique

![Historique](./assets/historique.png)


---

## Installation

### Prérequis

- Node.js / npm  
-Backend : 
 Python : 
 FastAPI pour l’API
 SQLAlchemy + SQLite (ou PostgreSQL / MySQL)
 OpenCV / deepface pour détection d’émotions
 Uvicorn 

## Installion :  
npm install 
Lancer le serveur de développement : 
npm run serve

# Installer les dépendances backend
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt

## Lancer le serveur Python 
uvicorn main:app --reload 



## Utilisation

Accédez à la page d’analyse via l’interface principale.

Choisissez Webcam pour capturer votre photo ou Téléverser une image depuis locale .

L’application détectera automatiquement l’émotion dominante.

Visualisez le résumé, les pourcentages de chaque émotion et les conseils personnalisés.

Vous pouvez lire les résultats à haute voix ou télécharger l’historique.

## Améliorations futures

- Authentification et sécurisation renforcée (login sécurisé, JWT, rôles, HTTPS).


- Notifications basées sur certaines émotions détectées. 
- Analyse en temps réel : le système détecte les émotions instantanément pendant que la caméra est ouverte, sans nécessiter de capture d’image préalable. 
-  Optimisation de l'interface et du design pour une expérience utilisateur plus fluide.