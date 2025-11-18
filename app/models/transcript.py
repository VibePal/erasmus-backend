from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
import uuid


class TranscriptFile(Base):
    """Model for storing transcript file metadata and content."""
    __tablename__ = "transcript_files"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # File information
    file_id = Column(String, unique=True, nullable=False, index=True)  # The ID used in API requests
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=True)  # Path to file if stored locally
    file_url = Column(String, nullable=True)  # URL if stored in cloud storage
    file_size = Column(Integer, nullable=True)  # Size in bytes
    
    # Content (can store directly or reference external storage)
    content = Column(Text, nullable=True)  # Store transcript content directly
    
    # Metadata
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    user = relationship("User", backref="transcript_files")

