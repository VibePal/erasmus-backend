from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.models.transcript import TranscriptFile
from app.schemas.content import (
    ContentGenerationRequest,
    ContentGenerationResponse,
    ContentGenerationData,
    PlatformContent,
    ContentMetadata,
    ErrorResponse,
    TranscriptUploadResponse,
    TranscriptListResponse,
    TranscriptFileData,
    BlogWriteupsRequest,
    BlogWriteupsResponse,
    BlogWriteupsData,
    BlogWriteupsContent,
    BlogShortContent,
    ArticleFullContent,
    EpisodeNotesContent,
    TimestampItem
)
from app.core.security import get_current_user
from app.core.config import settings
from app.core.prompts import (
    get_content_generation_prompt,
    get_system_message,
    get_blog_writeups_prompt,
    get_blog_writeups_system_message
)
from datetime import datetime
import uuid
import json
import os
import tempfile
from openai import OpenAI
from typing import Dict, Any, Optional
from docx import Document

router = APIRouter()

# Initialize OpenAI client
openai_client = OpenAI(api_key=settings.OPENAI_API)

# Temporary file storage directory (using system temp directory)
TEMP_UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "transcript_uploads")
os.makedirs(TEMP_UPLOAD_DIR, exist_ok=True)


def extract_text_from_docx(file_path: str) -> str:
    """Extract text content from a .docx file."""
    try:
        doc = Document(file_path)
        paragraphs = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                paragraphs.append(paragraph.text.strip())
        return "\n\n".join(paragraphs)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to extract text from .docx file: {str(e)}"
        )

# All supported platforms
ALL_PLATFORMS = ["instagram", "tiktok", "youtube", "linkedin", "facebook", "twitter"]

# Platform-specific content types and deliverables
PLATFORM_CONFIGS = {
    "instagram": {
        "platform": "Instagram",
        "content_type": "Post + Story + Reel Caption",
        "deliverables": ["Caption", "Hashtags", "Reel Caption", "Visual Concept"]
    },
    "tiktok": {
        "platform": "TikTok",
        "content_type": "Short Clip Ideas + Caption + Hashtags",
        "deliverables": ["Clip Ideas", "Captions", "Hashtags"]
    },
    "youtube": {
        "platform": "YouTube",
        "content_type": "Video Description + Title + Thumbnail Concept",
        "deliverables": ["Video Title", "Video Description", "Thumbnail Concept", "Timestamps"]
    },
    "linkedin": {
        "platform": "LinkedIn",
        "content_type": "Post + Discussion Prompt",
        "deliverables": ["Post Text", "Discussion Question", "Image Suggestion"]
    },
    "facebook": {
        "platform": "Facebook",
        "content_type": "Post + Description + CTA",
        "deliverables": ["Post", "Call-to-Action", "Highlight Quote"]
    },
    "twitter": {
        "platform": "X (Twitter)",
        "content_type": "Tweet Thread + Quote Tweet",
        "deliverables": ["Tweet Thread", "Quote Tweet", "Hashtags"]
    }
}


def get_transcript_content(transcript_file_id: str, db: Session, user_id: int) -> str:
    """
    Retrieve transcript content from file.
    
    This function tries multiple methods:
    1. Query TranscriptFile model (if using database storage)
    2. Read from file path (if stored locally)
    3. Download from URL (if stored in cloud)
    
    You can customize this based on your file storage system.
    """
    # Try to find transcript file in database
    transcript_file = db.query(TranscriptFile).filter(
        TranscriptFile.file_id == transcript_file_id,
        TranscriptFile.user_id == user_id
    ).first()
    
    if transcript_file:
        # If content is stored directly in database
        if transcript_file.content:
            return transcript_file.content
        
        # If file path is stored, try to read from file
        if transcript_file.file_path:
            try:
                with open(transcript_file.file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to read transcript file: {str(e)}"
                )
        
        # If URL is stored, you could download it here
        if transcript_file.file_url:
            # TODO: Implement cloud storage download if needed
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="Cloud storage download not yet implemented"
            )
    
    # If not found in database, raise error
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Transcript file not found: {transcript_file_id}"
    )


def generate_content_with_openai(
    transcript: str,
    vibe: str,
    platform: str,
    special_instructions: Optional[str] = None,
    episode_metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Generate content for a specific platform using OpenAI."""
    
    platform_config = PLATFORM_CONFIGS[platform]
    
    # Use prompt template
    full_prompt = get_content_generation_prompt(
        platform=platform,
        platform_config=platform_config,
        vibe=vibe,
        transcript=transcript,
        special_instructions=special_instructions,
        episode_metadata=episode_metadata
    )
    
    try:
        # Use GPT-4 Turbo or GPT-3.5 Turbo for JSON mode support
        response = openai_client.chat.completions.create(
            model="gpt-4-turbo-preview",  # or "gpt-3.5-turbo" for faster/cheaper
            messages=[
                {
                    "role": "system",
                    "content": get_system_message()
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            temperature=0.7,
            response_format={"type": "json_object"}  # Force JSON response (requires compatible model)
        )
        
        content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present (fallback)
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        # Parse JSON response
        deliverables_data = json.loads(content)
        
        return deliverables_data
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse OpenAI response as JSON: {str(e)}. Response: {content[:200]}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OpenAI API error: {str(e)}"
        )


@router.post("/upload/transcript", response_model=TranscriptUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_transcript_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a transcript file (.docx) and extract its content.
    
    The file is stored temporarily, content is extracted and saved to the database.
    Returns a file_id that can be used in the content generation endpoint.
    """
    
    # Validate file type
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file provided"
        )
    
    # Check if file is .docx
    if not file.filename.lower().endswith('.docx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .docx files are supported"
        )
    
    # Generate unique file_id
    file_id = f"file_{datetime.utcnow().strftime('%Y_%m_%d')}_{str(uuid.uuid4())[:8]}"
    
    # Save file temporarily
    temp_file_path = None
    try:
        # Create temporary file
        temp_file_path = os.path.join(TEMP_UPLOAD_DIR, f"{file_id}_{file.filename}")
        
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Save to temporary location
        with open(temp_file_path, 'wb') as f:
            f.write(file_content)
        
        # Extract text from .docx
        transcript_content = extract_text_from_docx(temp_file_path)
        
        if not transcript_content or len(transcript_content.strip()) < 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded file appears to be empty or contains no readable text"
            )
        
        # Create database record
        transcript_file = TranscriptFile(
            file_id=file_id,
            user_id=current_user.id,
            file_name=file.filename,
            file_path=temp_file_path,  # Store temp path for reference
            file_size=file_size,
            content=transcript_content  # Store extracted content in database
        )
        
        db.add(transcript_file)
        db.commit()
        db.refresh(transcript_file)
        
        return TranscriptUploadResponse(
            success=True,
            message="Transcript file uploaded and processed successfully",
            data=TranscriptFileData(
                file_id=file_id,
                file_name=file.filename,
                file_size=file_size,
                content_length=len(transcript_content),
                uploaded_at=transcript_file.uploaded_at.isoformat() if transcript_file.uploaded_at else None
            )
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        # Clean up temp file if it exists
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except:
                pass
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload and process transcript file: {str(e)}"
        )


@router.get("/transcripts", response_model=TranscriptListResponse)
async def list_transcript_files(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all transcript files uploaded by the current user.
    """
    try:
        transcript_files = db.query(TranscriptFile).filter(
            TranscriptFile.user_id == current_user.id
        ).order_by(TranscriptFile.uploaded_at.desc()).all()
        
        files_data = [
            TranscriptFileData(
                file_id=file.file_id,
                file_name=file.file_name,
                file_size=file.file_size or 0,
                content_length=len(file.content) if file.content else 0,
                uploaded_at=file.uploaded_at.isoformat() if file.uploaded_at else None
            )
            for file in transcript_files
        ]
        
        return TranscriptListResponse(
            success=True,
            message="Transcript files retrieved successfully",
            data=files_data
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve transcript files: {str(e)}"
        )


@router.post("/generate/social-media", response_model=ContentGenerationResponse, status_code=status.HTTP_200_OK)
async def generate_social_media_content(
    request: ContentGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate social media content for all platforms based on a transcript file.
    
    This endpoint generates platform-optimized content for Instagram, TikTok, YouTube,
    LinkedIn, Facebook, and Twitter based on the provided transcript and vibe.
    """
    
    try:
        # Retrieve transcript content
        transcript_content = get_transcript_content(request.transcript_file_id, db, current_user.id)
        
        # Prepare episode metadata
        episode_metadata = None
        if request.metadata:
            episode_metadata = {
                "episode_title": request.metadata.episode_title,
                "episode_date": request.metadata.episode_date,
                "duration": request.metadata.duration
            }
        
        # Generate content for all platforms (always all 6 platforms)
        platform_content_list = []
        
        for platform_id in ALL_PLATFORMS:
            platform_config = PLATFORM_CONFIGS[platform_id]
            
            # Generate content using OpenAI
            deliverables_data = generate_content_with_openai(
                transcript=transcript_content,
                vibe=request.vibe,
                platform=platform_id,
                special_instructions=request.special_instructions,
                episode_metadata=episode_metadata
            )
            
            # Create platform content object
            platform_content = PlatformContent(
                platform=platform_config["platform"],
                platform_id=platform_id,
                content_type=platform_config["content_type"],
                deliverables=deliverables_data
            )
            
            platform_content_list.append(platform_content)
        
        # Generate content ID
        content_id = f"content_{datetime.utcnow().strftime('%Y_%m_%d')}_{str(uuid.uuid4())[:8]}"
        
        # Prepare metadata
        response_metadata = None
        if request.episode_id or (request.metadata and request.metadata.episode_title):
            response_metadata = ContentMetadata(
                episode_id=request.episode_id,
                episode_title=request.metadata.episode_title if request.metadata else None,
                episode_date=request.metadata.episode_date if request.metadata else None
            )
        
        # Create response data
        response_data = ContentGenerationData(
            content_id=content_id,
            generated_at=datetime.utcnow().isoformat() + "Z",
            vibe=request.vibe,
            platforms=ALL_PLATFORMS,
            platform_content=platform_content_list,
            metadata=response_metadata
        )
        
        return ContentGenerationResponse(
            success=True,
            data=response_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating content: {str(e)}"
        )


def generate_blog_writeups_with_openai(
    transcript: str,
    writeup_length: str,
    summary_tone: str,
    writeup_perspective: str,
    special_instructions: Optional[str] = None,
    episode_metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Generate blog writeups using OpenAI."""
    
    # Use prompt template
    full_prompt = get_blog_writeups_prompt(
        transcript=transcript,
        writeup_length=writeup_length,
        summary_tone=summary_tone,
        writeup_perspective=writeup_perspective,
        special_instructions=special_instructions,
        episode_metadata=episode_metadata
    )
    
    try:
        # Use GPT-4 Turbo for better quality blog content
        response = openai_client.chat.completions.create(
            model="gpt-4-turbo-preview",  # or "gpt-3.5-turbo" for faster/cheaper
            messages=[
                {
                    "role": "system",
                    "content": get_blog_writeups_system_message()
                },
                {
                    "role": "user",
                    "content": full_prompt
                }
            ],
            temperature=0.7,
            response_format={"type": "json_object"}  # Force JSON response
        )
        
        content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present (fallback)
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()
        
        # Parse JSON response
        writeups_data = json.loads(content)
        
        return writeups_data
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse OpenAI response as JSON: {str(e)}. Response: {content[:200]}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OpenAI API error: {str(e)}"
        )


@router.post("/generate/blog-writeups", response_model=BlogWriteupsResponse, status_code=status.HTTP_200_OK)
async def generate_blog_writeups(
    request: BlogWriteupsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate blog writeups (blog short, article full, episode notes) from a transcript file.
    
    This endpoint generates three types of blog content:
    - Blog Short: A concise summary article
    - Article Full: A comprehensive article
    - Episode Notes: Structured show notes with key topics, takeaways, and timestamps
    """
    
    try:
        # Retrieve transcript content
        transcript_content = get_transcript_content(request.transcript_file_id, db, current_user.id)
        
        # Prepare episode metadata
        episode_metadata = None
        if request.metadata:
            episode_metadata = {
                "episode_title": request.metadata.episode_title,
                "episode_date": request.metadata.episode_date,
                "duration": request.metadata.duration
            }
        
        # Generate blog writeups using OpenAI
        writeups_data = generate_blog_writeups_with_openai(
            transcript=transcript_content,
            writeup_length=request.writeup_length,
            summary_tone=request.summary_tone,
            writeup_perspective=request.writeup_perspective,
            special_instructions=request.special_instructions,
            episode_metadata=episode_metadata
        )
        
        # Parse the response and create structured objects
        blog_short_data = writeups_data.get("blog_short", {})
        article_full_data = writeups_data.get("article_full", {})
        episode_notes_data = writeups_data.get("episode_notes", {})
        
        # Convert timestamps to TimestampItem objects
        timestamps_list = []
        if "timestamps" in episode_notes_data:
            for ts in episode_notes_data.get("timestamps", []):
                timestamps_list.append(
                    TimestampItem(
                        time=ts.get("time", ""),
                        topic=ts.get("topic", "")
                    )
                )
        
        # Create content objects
        blog_content = BlogWriteupsContent(
            blog_short=BlogShortContent(
                title=blog_short_data.get("title", ""),
                content=blog_short_data.get("content", ""),
                word_count=blog_short_data.get("word_count", 0)
            ),
            article_full=ArticleFullContent(
                title=article_full_data.get("title", ""),
                content=article_full_data.get("content", ""),
                word_count=article_full_data.get("word_count", 0)
            ),
            episode_notes=EpisodeNotesContent(
                title=episode_notes_data.get("title", ""),
                content=episode_notes_data.get("content", ""),
                key_topics=episode_notes_data.get("key_topics", []),
                key_takeaways=episode_notes_data.get("key_takeaways", []),
                timestamps=timestamps_list
            )
        )
        
        # Generate content ID
        content_id = f"content_{datetime.utcnow().strftime('%Y_%m_%d')}_{str(uuid.uuid4())[:8]}"
        
        # Prepare metadata
        response_metadata = None
        if request.episode_id or (request.metadata and request.metadata.episode_title):
            response_metadata = ContentMetadata(
                episode_id=request.episode_id,
                episode_title=request.metadata.episode_title if request.metadata else None,
                episode_date=request.metadata.episode_date if request.metadata else None
            )
        
        # Create response data
        response_data = BlogWriteupsData(
            content_id=content_id,
            generated_at=datetime.utcnow().isoformat() + "Z",
            writeup_length=request.writeup_length,
            summary_tone=request.summary_tone,
            writeup_perspective=request.writeup_perspective,
            content=blog_content,
            metadata=response_metadata
        )
        
        return BlogWriteupsResponse(
            success=True,
            data=response_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error generating blog writeups: {str(e)}")
        print(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating blog writeups: {str(e)}"
        )

