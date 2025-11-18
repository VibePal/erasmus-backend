from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.onboarding import Onboarding
from app.models.user import User
from app.schemas.onboarding import OnboardingRequest, OnboardingResponse, OnboardingData
from app.core.security import get_current_user
from datetime import datetime
import uuid

router = APIRouter()


@router.post("/", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
async def create_onboarding(
    onboarding_data: OnboardingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new onboarding record for the authenticated user.
    
    This endpoint allows users to submit their podcast and creator information
    as part of the onboarding process.
    """
    
    # Check if user already has an onboarding record
    existing_onboarding = db.query(Onboarding).filter(Onboarding.user_id == current_user.id).first()
    
    if existing_onboarding:
        # Update existing onboarding
        try:
            existing_onboarding.podcast_name = onboarding_data.podcast.name
            existing_onboarding.podcast_description = onboarding_data.podcast.description
            existing_onboarding.podcast_topics = onboarding_data.podcast.topics
            existing_onboarding.podcast_tone = onboarding_data.podcast.tone
            existing_onboarding.podcast_audience = onboarding_data.podcast.audience
            existing_onboarding.podcast_goal = onboarding_data.podcast.goal
            existing_onboarding.podcast_languages = onboarding_data.podcast.languages
            existing_onboarding.creator_bio = onboarding_data.creator.bio
            existing_onboarding.creator_writing_style = onboarding_data.creator.writing_style
            existing_onboarding.creator_platforms = onboarding_data.creator.platforms
            existing_onboarding.completed = onboarding_data.completed
            existing_onboarding.timestamp = onboarding_data.timestamp
            
            # Mark user's onboarding as completed
            current_user.onboarding_completed = True
            
            db.commit()
            db.refresh(existing_onboarding)
            db.refresh(current_user)
        except Exception as e:
            db.rollback()
            import traceback
            error_trace = traceback.format_exc()
            print(f"Error updating onboarding: {str(e)}")
            print(f"Traceback: {error_trace}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update onboarding: {str(e)}"
            )
        
        # Prepare response data
        response_data = OnboardingData(
            user_id=current_user.id,
            onboarding_id=existing_onboarding.id,
            podcast=onboarding_data.podcast,
            creator=onboarding_data.creator,
            completed=onboarding_data.completed,
            timestamp=onboarding_data.timestamp,
            created_at=existing_onboarding.created_at,
            updated_at=existing_onboarding.updated_at
        )
        
        return OnboardingResponse(
            success=True,
            message="Onboarding updated successfully",
            data=response_data
        )
    
    # Create new onboarding record
    new_onboarding = Onboarding(
        user_id=current_user.id,
        podcast_name=onboarding_data.podcast.name,
        podcast_description=onboarding_data.podcast.description,
        podcast_topics=onboarding_data.podcast.topics,
        podcast_tone=onboarding_data.podcast.tone,
        podcast_audience=onboarding_data.podcast.audience,
        podcast_goal=onboarding_data.podcast.goal,
        podcast_languages=onboarding_data.podcast.languages,
        creator_bio=onboarding_data.creator.bio,
        creator_writing_style=onboarding_data.creator.writing_style,
        creator_platforms=onboarding_data.creator.platforms,
        completed=onboarding_data.completed,
        timestamp=onboarding_data.timestamp
    )
    
    try:
        db.add(new_onboarding)
        
        # Mark user's onboarding as completed
        current_user.onboarding_completed = True
        
        db.commit()
        db.refresh(new_onboarding)
        db.refresh(current_user)
        
        # Prepare response data
        response_data = OnboardingData(
            user_id=current_user.id,
            onboarding_id=new_onboarding.id,
            podcast=onboarding_data.podcast,
            creator=onboarding_data.creator,
            completed=onboarding_data.completed,
            timestamp=onboarding_data.timestamp,
            created_at=new_onboarding.created_at,
            updated_at=new_onboarding.updated_at
        )
        
        return OnboardingResponse(
            success=True,
            message="Onboarding completed successfully",
            data=response_data
        )
        
    except Exception as e:
        db.rollback()
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error creating onboarding: {str(e)}")
        print(f"Traceback: {error_trace}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create onboarding: {str(e)}"
        )


@router.get("/", response_model=OnboardingResponse)
async def get_onboarding(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the current user's onboarding information.
    """
    onboarding = db.query(Onboarding).filter(Onboarding.user_id == current_user.id).first()
    
    if not onboarding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Onboarding information not found"
        )
    
    # Convert database record to response format
    from app.schemas.onboarding import PodcastInfo, CreatorInfo
    
    podcast_info = PodcastInfo(
        name=onboarding.podcast_name,
        description=onboarding.podcast_description,
        topics=onboarding.podcast_topics,
        tone=onboarding.podcast_tone,
        audience=onboarding.podcast_audience,
        goal=onboarding.podcast_goal,
        languages=onboarding.podcast_languages
    )
    
    creator_info = CreatorInfo(
        bio=onboarding.creator_bio,
        writing_style=onboarding.creator_writing_style,
        platforms=onboarding.creator_platforms
    )
    
    response_data = OnboardingData(
        user_id=current_user.id,
        onboarding_id=onboarding.id,
        podcast=podcast_info,
        creator=creator_info,
        completed=onboarding.completed,
        timestamp=onboarding.timestamp,
        created_at=onboarding.created_at,
        updated_at=onboarding.updated_at
    )
    
    return OnboardingResponse(
        success=True,
        message="Onboarding information retrieved successfully",
        data=response_data
    )


@router.get("/status")
async def get_onboarding_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check if the current user has completed onboarding.
    Returns a simple status indicating whether onboarding is required.
    """
    # Check if user has completed onboarding
    has_completed = current_user.onboarding_completed
    
    # Also check if onboarding record exists
    onboarding = db.query(Onboarding).filter(Onboarding.user_id == current_user.id).first()
    
    return {
        "onboarding_completed": has_completed,
        "has_onboarding_data": onboarding is not None,
        "requires_onboarding": not has_completed
    }
