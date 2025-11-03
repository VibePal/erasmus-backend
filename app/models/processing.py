from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
import uuid


class Processing(Base):
    __tablename__ = "processings"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Processing request data
    output_type = Column(String, nullable=False)  # social-media, reels-highlights, blog-writeups
    refinements = Column(JSON, nullable=False)  # Store the refinements object as JSON
    
    # Metadata
    timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Status tracking
    status = Column(String, default="pending")  # pending, processing, completed, failed
    result = Column(Text, nullable=True)  # Store the generated content
    
    # Relationship
    user = relationship("User", back_populates="processings")
