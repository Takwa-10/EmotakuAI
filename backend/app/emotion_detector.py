from deepface import DeepFace
import cv2
import numpy as np
import os
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class EmotionDetector:
    def __init__(self):
        self.supported_emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
        self.emotion_fr = {
            'angry': 'En colère',
            'disgust': 'Dégoût',
            'fear': 'Peur',
            'happy': 'Heureux',
            'sad': 'Triste',
            'surprise': 'Surpris',
            'neutral': 'Neutre'
        }
        
        self.advice_fr = {
            'angry': "Prenez quelques respirations profondes. Essayez de comprendre la source de votre colère et exprimez-la de manière constructive. Une petite pause peut vous aider à retrouver votre calme.",
            'disgust': "Cette émotion signale quelque chose qui vous déplaît profondément. Identifiez la source et éloignez-vous-en si nécessaire. Prenez du recul pour analyser la situation.",
            'fear': "La peur est une émotion naturelle qui nous protège. Essayez de comprendre ce qui vous effraie et prenez des petites mesures progressives pour y faire face.",
            'happy': "Profitez de ce moment positif ! Votre bonne humeur est contagieuse - partagez-la avec votre entourage. C'est le moment idéal pour entreprendre de nouvelles choses.",
            'sad': "Prenez le temps de vous ressourcer. Parler à un proche, pratiquer une activité que vous aimez ou vous promener en nature peut vous aider à vous sentir mieux.",
            'surprise': "La surprise peut être stimulante ! Profitez de cette émotion pour voir les choses sous un nouvel angle. C'est une occasion d'apprentissage.",
            'neutral': "Un état neutre est idéal pour la réflexion et la prise de décision éclairée. Profitez de cette sérénité pour vous concentrer sur vos objectifs."
        }
        
        logger.info(" Détecteur d'émotions initialisé")

    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        try:
            logger.info(f"Analyse de l'image: {image_path}")
            
            # Vérifier que le fichier existe
            if not os.path.exists(image_path):
                logger.error(f" Fichier introuvable: {image_path}")
                return None

            # Analyser l'image avec DeepFace
            try:
                analysis = DeepFace.analyze(
                    img_path=image_path,
                    actions=['emotion'],
                    enforce_detection=True,
                    detector_backend='opencv',
                    silent=True
                )
            except Exception as e:
                logger.error(f" Erreur DeepFace: {str(e)}")
                return None
            
            # DeepFace retourne parfois une liste
            if isinstance(analysis, list):
                analysis = analysis[0]
            
            # Extraire les résultats d'émotion
            emotion_results = analysis['emotion']
            dominant_emotion = analysis['dominant_emotion']
            
            logger.info(f" Émotion détectée: {dominant_emotion}")

            # Traduire les émotions en français
            emotion_results_fr = {}
            for emotion_en, confidence in emotion_results.items():
                emotion_fr = self.emotion_fr.get(emotion_en, emotion_en)
                emotion_results_fr[emotion_fr] = float(confidence)

            # Générer le rapport en français
            result = {
                "emotion": emotion_results_fr,
                "dominant_emotion": self.emotion_fr.get(dominant_emotion, dominant_emotion),
                "confidence": float(emotion_results[dominant_emotion]),
                "face_region": analysis.get('region', {}),
                "summary": self._generate_summary(dominant_emotion, emotion_results[dominant_emotion]),
                "advice": self.advice_fr.get(dominant_emotion, "Prenez soin de vous aujourd'hui."),
                "image_path": f"/static/{os.path.basename(image_path)}"
            }
            
            return result
            
        except Exception as e:
            logger.error(f" Erreur lors de l'analyse: {str(e)}")
            return None

    def _generate_summary(self, emotion: str, confidence: float) -> str:
        emotion_fr = self.emotion_fr.get(emotion, emotion)
        confidence_percent = confidence
        
        summaries = {
            'angry': f"Votre expression montre de la colère ({confidence_percent:.1f}%). Cette émotion peut indiquer une frustration ou un besoin non satisfait. Il est important de reconnaître cette émotion pour mieux la gérer.",
            'disgust': f"Vous exprimez du dégoût ({confidence_percent:.1f}%). Cette émotion signale généralement un rejet ou une aversion face à une situation ou un objet particulier.",
            'fear': f"Votre visage montre des signes de peur ({confidence_percent:.1f}%). C'est une réaction naturelle face à l'inconnu ou à une situation perçue comme menaçante.",
            'happy': f"Vous semblez heureux ({confidence_percent:.1f}%) ! Votre expression positive rayonne et peut influencer positivement votre entourage.",
            'sad': f"Votre expression traduit de la tristesse ({confidence_percent:.1f}%). C'est une émotion naturelle lors de moments difficiles ou de pertes. Permettez-vous de la ressentir.",
            'surprise': f"Vous semblez surpris ({confidence_percent:.1f}%). Cette émotion apparaît face à l'inattendu et peut être positive ou négative selon le contexte.",
            'neutral': f"Votre expression est neutre ({confidence_percent:.1f}%). Cet état peut indiquer la réflexion, le calme ou une certaine réserve émotionnelle."
        }
        
        return summaries.get(emotion, f"Émotion {emotion_fr} détectée avec {confidence_percent:.1f}% de confiance.")

    def analyze_webcam_frame(self, frame):
        """
        Méthode pour analyser une frame de webcam en temps réel
        """
        try:
            # Sauvegarder temporairement la frame
            temp_path = "temp_webcam_frame.jpg"
            cv2.imwrite(temp_path, frame)
            
            # Analyser l'image
            result = self.analyze_image(temp_path)
            
            # Nettoyer le fichier temporaire
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
            return result
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'analyse webcam: {str(e)}")
            return None