import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

# Créer le dossier static s'il n'existe pas
STATIC_DIR.mkdir(exist_ok=True)

class Settings:
    APP_NAME = "Emotion Analysis API"
    VERSION = "1.0.0"
    DESCRIPTION = "API for facial emotion analysis using DeepFace"
    
    # Configuration de la base de données
    DATABASE_URL = "sqlite:///./emotion_analysis.db"
    
    # Configuration CORS
    ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8081",
    "http://127.0.0.1:8081",
    "http://localhost:8000",
    "http://127.0.0.1:8000"
    ]

settings = Settings()