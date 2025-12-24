from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()

class EmotionAnalysis(Base):
    __tablename__ = "emotion_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    emotion = Column(String, index=True)
    confidence = Column(Float)
    analysis_date = Column(DateTime, default=datetime.now)