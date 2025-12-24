from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
import os
import uuid
from datetime import datetime
import logging
import shutil

from app.emotion_detector import EmotionDetector
from app.database import SessionLocal, init_db
from app.models import EmotionAnalysis
from app.config import settings, STATIC_DIR

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialiser la base de données
init_db()

# Initialiser le détecteur d'émotions
emotion_detector = EmotionDetector()

# Monter les fichiers statiques
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
async def startup_event():
    logger.info(" Emotion Analysis API démarrée")
    logger.info(f" Dossier static: {STATIC_DIR}")
    logger.info(f" Documentation disponible sur: http://localhost:8000/docs")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info(" Emotion Analysis API arrêtée")

@app.get("/")
async def root():
    return {
        "message": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "running",
        "endpoints": {
            "documentation": "/docs",
            "health": "/api/health",
            "analyze": "/api/analyze-image",
            "history": "/api/history",
            "stats": "/api/stats"
        }
    }

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "service": settings.APP_NAME
    }

@app.post("/api/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyse une image pour détecter les émotions faciales
    """
    try:
        # Valider le type de fichier
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400, 
                detail="Le fichier doit être une image (JPEG, PNG, etc.)"
            )
        
        # Générer un nom de fichier unique
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
        filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = STATIC_DIR / filename
        
        logger.info(f" Réception de l'image: {file.filename} -> {filename}")
        
        # Sauvegarder le fichier
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f" Image sauvegardée: {filename}")
        
        # Analyser l'image
        analysis_result = emotion_detector.analyze_image(str(file_path))
        
        if not analysis_result:
            # Supprimer l'image si l'analyse a échoué
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(
                status_code=400, 
                detail="Aucun visage détecté dans l'image. Veuillez essayer avec une autre photo."
            )
        
        # Sauvegarder l'analyse dans la base de données
        db = SessionLocal()
        try:
            emotion_analysis = EmotionAnalysis(
                filename=filename,
                emotion=analysis_result["dominant_emotion"],
                confidence=analysis_result["confidence"],
                analysis_date=datetime.now()
            )
            db.add(emotion_analysis)
            db.commit()
            analysis_result["analysis_id"] = emotion_analysis.id
            logger.info(f" Analyse sauvegardée en base (ID: {emotion_analysis.id}, Emotion: {emotion_analysis.emotion})")
        except Exception as e:
            db.rollback()
            logger.error(f" Erreur base de données: {str(e)}")
            raise HTTPException(status_code=500, detail="Erreur lors de la sauvegarde des données")
        finally:
            db.close()
        
        return JSONResponse(content=analysis_result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f" Erreur lors de l'analyse: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Erreur lors du traitement de l'image: {str(e)}"
        )

@app.get("/api/history")
async def get_analysis_history(limit: int = 50, offset: int = 0):
    """
    Récupère l'historique des analyses
    """
    db = SessionLocal()
    try:
        analyses = db.query(EmotionAnalysis)\
            .order_by(EmotionAnalysis.analysis_date.desc())\
            .offset(offset)\
            .limit(limit)\
            .all()
        
        history_data = []
        for analysis in analyses:
            history_data.append({
                "id": analysis.id,
                "filename": analysis.filename,
                "emotion": analysis.emotion,
                "confidence": analysis.confidence,
                "analysis_date": analysis.analysis_date.isoformat(),
                "image_url": f"/static/{analysis.filename}"
            })
        
        logger.info(f" Récupération de {len(history_data)} analyses depuis l'historique")
        return {"history": history_data, "count": len(history_data)}
        
    except Exception as e:
        logger.error(f" Erreur lors de la récupération de l'historique: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")
    finally:
        db.close()

@app.get("/api/stats")
async def get_statistics():
    """
    Récupère les statistiques des analyses
    """
    db = SessionLocal()
    try:
        from sqlalchemy import func
        from datetime import timedelta
        
        # Compter les émotions par type
        emotion_stats = db.query(
            EmotionAnalysis.emotion,
            func.count(EmotionAnalysis.id)
        ).group_by(EmotionAnalysis.emotion).all()
        
        # Analyses des dernières 24 heures
        day_ago = datetime.now() - timedelta(hours=24)
        daily_analyses = db.query(EmotionAnalysis).filter(
            EmotionAnalysis.analysis_date >= day_ago
        ).count()
        
        # Analyses de la semaine
        week_ago = datetime.now() - timedelta(days=7)
        weekly_analyses = db.query(EmotionAnalysis).filter(
            EmotionAnalysis.analysis_date >= week_ago
        ).count()
        
        # Émotion la plus fréquente
        most_frequent = db.query(
            EmotionAnalysis.emotion,
            func.count(EmotionAnalysis.id).label('count')
        ).group_by(EmotionAnalysis.emotion)\
         .order_by(func.count(EmotionAnalysis.id).desc())\
         .first()
        
        stats = {
            "emotion_distribution": {emotion: count for emotion, count in emotion_stats},
            "total_analyses": sum(count for _, count in emotion_stats),
            "daily_analyses": daily_analyses,
            "weekly_analyses": weekly_analyses,
            "most_frequent_emotion": most_frequent[0] if most_frequent else None,
            "most_frequent_count": most_frequent[1] if most_frequent else 0
        }
        
        logger.info(f" Statistiques générées: {stats['total_analyses']} analyses totales")
        return stats
        
    except Exception as e:
        logger.error(f" Erreur lors de la récupération des stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")
    finally:
        db.close()

@app.delete("/api/analysis/{analysis_id}")
async def delete_analysis(analysis_id: int):
    """
    Supprime une analyse spécifique
    """
    db = SessionLocal()
    try:
        analysis = db.query(EmotionAnalysis).filter(EmotionAnalysis.id == analysis_id).first()
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analyse non trouvée")
        
        # Supprimer le fichier image
        file_path = STATIC_DIR / analysis.filename
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f" Fichier supprimé: {analysis.filename}")
        
        # Supprimer l'entrée de la base de données
        db.delete(analysis)
        db.commit()
        
        logger.info(f" Analyse supprimée (ID: {analysis_id})")
        return {"message": "Analyse supprimée avec succès"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f" Erreur lors de la suppression: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de la suppression")
    finally:
        db.close()

@app.get("/api/analysis/{analysis_id}")
async def get_analysis(analysis_id: int):
    """
    Récupère une analyse spécifique par son ID
    """
    db = SessionLocal()
    try:
        analysis = db.query(EmotionAnalysis).filter(EmotionAnalysis.id == analysis_id).first()
        
        if not analysis:
            raise HTTPException(status_code=404, detail="Analyse non trouvée")
        
        analysis_data = {
            "id": analysis.id,
            "filename": analysis.filename,
            "emotion": analysis.emotion,
            "confidence": analysis.confidence,
            "analysis_date": analysis.analysis_date.isoformat(),
            "image_url": f"/static/{analysis.filename}"
        }
        
        return analysis_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la récupération de l'analyse: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur interne du serveur")
    finally:
        db.close()

# Gestion des erreurs
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f" Erreur non gérée: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Une erreur interne est survenue"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )