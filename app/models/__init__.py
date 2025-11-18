"""
Import all models here so they're registered with SQLAlchemy's Base.metadata.
This ensures automatic table creation works correctly.
"""
from app.models.user import User
from app.models.onboarding import Onboarding
from app.models.processing import Processing
from app.models.transcript import TranscriptFile

__all__ = ["User", "Onboarding", "Processing", "TranscriptFile"]
