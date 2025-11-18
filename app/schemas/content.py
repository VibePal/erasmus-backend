from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime


class MetadataRequest(BaseModel):
    """Episode metadata for content generation."""
    episode_title: Optional[str] = None
    episode_date: Optional[str] = None  # ISO 8601 format
    duration: Optional[float] = None  # Duration in seconds


class ContentGenerationRequest(BaseModel):
    """Request schema for social media content generation."""
    transcript_file_id: str = Field(..., min_length=1, description="The unique identifier for the uploaded transcript file")
    vibe: str = Field(..., description="The tone/style for content generation")
    platforms: Optional[List[str]] = Field(default=None, description="Array of platform IDs (optional - response always includes all 6 platforms)")
    episode_id: Optional[str] = None
    special_instructions: Optional[str] = None
    metadata: Optional[MetadataRequest] = None
    
    @field_validator('vibe')
    @classmethod
    def validate_vibe(cls, v):
        allowed_vibes = ["educational", "funny", "motivational", "thoughtful", "professional", "casual", "witty", "inspirational"]
        if v.lower() not in allowed_vibes:
            raise ValueError(f"Vibe must be one of: {', '.join(allowed_vibes)}")
        return v.lower()
    
    @field_validator('platforms')
    @classmethod
    def validate_platforms(cls, v):
        if v is None:
            return None
        allowed_platforms = ["instagram", "tiktok", "youtube", "linkedin", "facebook", "twitter"]
        for platform in v:
            if platform.lower() not in allowed_platforms:
                raise ValueError(f"Platform '{platform}' not allowed. Must be one of: {', '.join(allowed_platforms)}")
        return [p.lower() for p in v]


class PlatformDeliverables(BaseModel):
    """Platform-specific deliverables - flexible structure."""
    # Using Dict[str, Union[str, List[str]]] to handle different deliverable types
    # This will be validated dynamically based on platform
    pass


class PlatformContent(BaseModel):
    """Content generated for a specific platform."""
    platform: str
    platform_id: str
    content_type: str
    deliverables: Dict[str, Union[str, List[str]]]  # Flexible structure for different platforms


class ContentMetadata(BaseModel):
    """Metadata in the response."""
    episode_id: Optional[str] = None
    episode_title: Optional[str] = None
    episode_date: Optional[str] = None


class ContentGenerationData(BaseModel):
    """Response data for content generation."""
    content_id: str
    generated_at: str  # ISO 8601
    vibe: str
    platforms: List[str]
    platform_content: List[PlatformContent]
    metadata: Optional[ContentMetadata] = None


class ContentGenerationResponse(BaseModel):
    """Response schema for content generation."""
    success: bool = True
    data: ContentGenerationData


class ErrorDetail(BaseModel):
    """Error detail structure."""
    field: Optional[str] = None
    reason: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response schema."""
    success: bool = False
    error: Dict[str, Any]  # Flexible error structure


class TranscriptFileData(BaseModel):
    """Transcript file data in response."""
    file_id: str
    file_name: str
    file_size: int
    content_length: int
    uploaded_at: Optional[str] = None


class TranscriptUploadResponse(BaseModel):
    """Response schema for transcript file upload."""
    success: bool = True
    message: str = "Transcript file uploaded successfully"
    data: TranscriptFileData


class TranscriptListResponse(BaseModel):
    """Response schema for listing transcript files."""
    success: bool = True
    message: str = "Transcript files retrieved successfully"
    data: List[TranscriptFileData]


# Blog Writeups Schemas
class BlogWriteupsRequest(BaseModel):
    """Request schema for blog writeups generation."""
    transcript_file_id: str = Field(..., min_length=1, description="The unique identifier for the uploaded transcript file")
    writeup_length: str = Field(..., description="Length of the writeup")
    summary_tone: str = Field(..., description="Tone for the summary")
    writeup_perspective: str = Field(..., description="Perspective for the writeup")
    episode_id: Optional[str] = None
    special_instructions: Optional[str] = None
    metadata: Optional[MetadataRequest] = None
    
    @field_validator('writeup_length')
    @classmethod
    def validate_writeup_length(cls, v):
        allowed_lengths = ["short", "medium", "long"]
        if v.lower() not in allowed_lengths:
            raise ValueError(f"Writeup length must be one of: {', '.join(allowed_lengths)}")
        return v.lower()
    
    @field_validator('summary_tone')
    @classmethod
    def validate_summary_tone(cls, v):
        allowed_tones = ["personal", "formal", "casual"]
        if v.lower() not in allowed_tones:
            raise ValueError(f"Summary tone must be one of: {', '.join(allowed_tones)}")
        return v.lower()
    
    @field_validator('writeup_perspective')
    @classmethod
    def validate_writeup_perspective(cls, v):
        allowed_perspectives = ["first", "third"]
        if v.lower() not in allowed_perspectives:
            raise ValueError(f"Writeup perspective must be one of: {', '.join(allowed_perspectives)}")
        return v.lower()


class TimestampItem(BaseModel):
    """Timestamp item for episode notes."""
    time: str  # e.g., "00:00"
    topic: str


class BlogShortContent(BaseModel):
    """Short blog content."""
    title: str
    content: str
    word_count: int


class ArticleFullContent(BaseModel):
    """Full article content."""
    title: str
    content: str
    word_count: int


class EpisodeNotesContent(BaseModel):
    """Episode notes content."""
    title: str
    content: str
    key_topics: List[str]
    key_takeaways: List[str]
    timestamps: List[TimestampItem]


class BlogWriteupsContent(BaseModel):
    """All blog writeups content."""
    blog_short: BlogShortContent
    article_full: ArticleFullContent
    episode_notes: EpisodeNotesContent


class BlogWriteupsData(BaseModel):
    """Response data for blog writeups generation."""
    content_id: str
    generated_at: str  # ISO 8601
    writeup_length: str
    summary_tone: str
    writeup_perspective: str
    content: BlogWriteupsContent
    metadata: Optional[ContentMetadata] = None


class BlogWriteupsResponse(BaseModel):
    """Response schema for blog writeups generation."""
    success: bool = True
    data: BlogWriteupsData

