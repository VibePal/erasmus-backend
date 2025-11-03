from pydantic import BaseModel, Field, validator
from typing import List, Optional, Union, Dict, Any
from datetime import datetime


class SocialMediaRefinements(BaseModel):
    vibe: str = Field(..., description="Content vibe")
    platforms: List[str] = Field(..., min_items=1, description="Target platforms")
    
    @validator('vibe')
    def validate_vibe(cls, v):
        allowed_vibes = ["educational", "funny", "motivational", "thoughtful"]
        if v not in allowed_vibes:
            raise ValueError(f"Vibe must be one of: {', '.join(allowed_vibes)}")
        return v
    
    @validator('platforms')
    def validate_platforms(cls, v):
        allowed_platforms = ["instagram", "tiktok", "youtube", "linkedin", "facebook", "twitter"]
        for platform in v:
            if platform not in allowed_platforms:
                raise ValueError(f"Platform '{platform}' not allowed. Must be one of: {', '.join(allowed_platforms)}")
        return v


class ReelsHighlightsRefinements(BaseModel):
    vibe: str = Field(..., description="Content vibe")
    platforms: List[str] = Field(..., min_items=1, description="Target platforms")
    
    @validator('vibe')
    def validate_vibe(cls, v):
        allowed_vibes = ["educational", "funny", "motivational", "thoughtful"]
        if v not in allowed_vibes:
            raise ValueError(f"Vibe must be one of: {', '.join(allowed_vibes)}")
        return v
    
    @validator('platforms')
    def validate_platforms(cls, v):
        allowed_platforms = ["instagram", "tiktok", "youtube", "linkedin", "facebook", "twitter"]
        for platform in v:
            if platform not in allowed_platforms:
                raise ValueError(f"Platform '{platform}' not allowed. Must be one of: {', '.join(allowed_platforms)}")
        return v


class BlogWriteupsRefinements(BaseModel):
    summary_tone: str = Field(..., description="Summary tone")
    writeup_length: str = Field(..., description="Writeup length")
    writeup_perspective: str = Field(..., description="Writeup perspective")
    
    @validator('summary_tone')
    def validate_summary_tone(cls, v):
        allowed_tones = ["personal", "formal", "casual"]
        if v not in allowed_tones:
            raise ValueError(f"Summary tone must be one of: {', '.join(allowed_tones)}")
        return v
    
    @validator('writeup_length')
    def validate_writeup_length(cls, v):
        allowed_lengths = ["short", "medium", "long"]
        if v not in allowed_lengths:
            raise ValueError(f"Writeup length must be one of: {', '.join(allowed_lengths)}")
        return v
    
    @validator('writeup_perspective')
    def validate_writeup_perspective(cls, v):
        allowed_perspectives = ["first", "third"]
        if v not in allowed_perspectives:
            raise ValueError(f"Writeup perspective must be one of: {', '.join(allowed_perspectives)}")
        return v


class ProcessingRequest(BaseModel):
    output_type: str = Field(..., description="Type of output to generate")
    refinements: Union[SocialMediaRefinements, ReelsHighlightsRefinements, BlogWriteupsRefinements] = Field(..., description="Refinements based on output type")
    timestamp: datetime = Field(..., description="ISO 8601 timestamp")
    
    @validator('output_type')
    def validate_output_type(cls, v):
        allowed_types = ["social-media", "reels-highlights", "blog-writeups"]
        if v not in allowed_types:
            raise ValueError(f"Output type must be one of: {', '.join(allowed_types)}")
        return v
    
    @validator('refinements')
    def validate_refinements_match_output_type(cls, v, values):
        output_type = values.get('output_type')
        
        if output_type == "social-media" and not isinstance(v, SocialMediaRefinements):
            raise ValueError("For 'social-media' output type, refinements must include vibe and platforms")
        elif output_type == "reels-highlights" and not isinstance(v, ReelsHighlightsRefinements):
            raise ValueError("For 'reels-highlights' output type, refinements must include vibe and platforms")
        elif output_type == "blog-writeups" and not isinstance(v, BlogWriteupsRefinements):
            raise ValueError("For 'blog-writeups' output type, refinements must include summaryTone, writeupLength, and writeupPerspective")
        
        return v


class ProcessingResponse(BaseModel):
    success: bool = True
    message: str = "Processing request submitted successfully"
    data: 'ProcessingData'


class ProcessingData(BaseModel):
    processing_id: str
    user_id: int
    output_type: str
    refinements: Dict[str, Any]
    timestamp: datetime
    status: str = "pending"
    created_at: datetime
    updated_at: datetime


class ProcessingStatusResponse(BaseModel):
    success: bool = True
    message: str = "Processing status retrieved successfully"
    data: 'ProcessingStatusData'


class ProcessingStatusData(BaseModel):
    processing_id: str
    user_id: int
    output_type: str
    refinements: Dict[str, Any]
    timestamp: datetime
    status: str
    result: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# Update forward references
ProcessingResponse.model_rebuild()
ProcessingStatusResponse.model_rebuild()
