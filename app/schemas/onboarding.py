from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class PodcastInfo(BaseModel):
    name: str = Field(..., min_length=1, description="Podcast name")
    description: str = Field(..., min_length=10, description="Multi-sentence description")
    topics: Optional[str] = Field(None, description="Main topics discussed")
    tone: str = Field(..., description="Podcast tone")
    audience: str = Field(..., min_length=5, description="Target audience description")
    goal: str = Field(..., description="Podcast goal")
    languages: Optional[str] = Field("English", description="Podcast languages")
    
    @validator('tone')
    def validate_tone(cls, v):
        allowed_tones = ["conversational", "educational", "inspiring", "entertaining", "professional"]
        if v not in allowed_tones:
            raise ValueError(f"Tone must be one of: {', '.join(allowed_tones)}")
        return v
    
    @validator('goal')
    def validate_goal(cls, v):
        allowed_goals = ["grow-listeners", "boost-engagement", "drive-traffic", "build-community", "monetize"]
        if v not in allowed_goals:
            raise ValueError(f"Goal must be one of: {', '.join(allowed_goals)}")
        return v


class CreatorInfo(BaseModel):
    bio: str = Field(..., min_length=10, description="Personal bio/description")
    writing_style: str = Field(..., description="Writing style")
    platforms: List[str] = Field(..., min_items=1, description="Array of platform IDs")
    
    @validator('writing_style')
    def validate_writing_style(cls, v):
        allowed_styles = ["conversational", "professional", "witty", "inspiring", "direct"]
        if v not in allowed_styles:
            raise ValueError(f"Writing style must be one of: {', '.join(allowed_styles)}")
        return v
    
    @validator('platforms')
    def validate_platforms(cls, v):
        allowed_platforms = ["tiktok", "instagram", "linkedin", "youtube", "twitter", "facebook"]
        for platform in v:
            if platform not in allowed_platforms:
                raise ValueError(f"Platform '{platform}' not allowed. Must be one of: {', '.join(allowed_platforms)}")
        return v


class OnboardingRequest(BaseModel):
    podcast: PodcastInfo
    creator: CreatorInfo
    completed: bool = True
    timestamp: datetime


class OnboardingResponse(BaseModel):
    success: bool = True
    message: str = "Onboarding completed successfully"
    data: 'OnboardingData'


class OnboardingData(BaseModel):
    user_id: int
    onboarding_id: str
    podcast: PodcastInfo
    creator: CreatorInfo
    completed: bool
    timestamp: datetime
    created_at: datetime
    updated_at: datetime


# Update forward reference
OnboardingResponse.model_rebuild()
