from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
import uuid


class Onboarding(Base):
    __tablename__ = "onboardings"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Podcast information
    podcast_name = Column(String, nullable=False)
    podcast_description = Column(Text, nullable=False)
    podcast_topics = Column(Text, nullable=True)
    podcast_tone = Column(String, nullable=False)
    podcast_audience = Column(Text, nullable=False)
    podcast_goal = Column(String, nullable=False)
    podcast_languages = Column(String, nullable=True, default="English")
    
    # Creator information
    creator_bio = Column(Text, nullable=False)
    creator_writing_style = Column(String, nullable=False)
    creator_platforms = Column(JSON, nullable=False)  # Array of platform IDs
    
    # Metadata
    completed = Column(Boolean, default=True)
    timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationship
    user = relationship("User", back_populates="onboarding")
