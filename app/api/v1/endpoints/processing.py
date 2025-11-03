from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.processing import Processing
from app.models.user import User
from app.schemas.processing import (
    ProcessingRequest, 
    ProcessingResponse, 
    ProcessingData,
    ProcessingStatusResponse,
    ProcessingStatusData
)
from app.core.security import get_current_user
from datetime import datetime
import uuid

router = APIRouter()


@router.post("/", response_model=ProcessingResponse, status_code=status.HTTP_201_CREATED)
async def create_processing_request(
    processing_data: ProcessingRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new processing request for the authenticated user.
    
    This endpoint allows users to submit content processing requests with
    different output types and refinements.
    """
    
    try:
        # Create new processing record
        new_processing = Processing(
            user_id=current_user.id,
            output_type=processing_data.output_type,
            refinements=processing_data.refinements.dict(),
            timestamp=processing_data.timestamp,
            status="pending"
        )
        
        db.add(new_processing)
        db.commit()
        db.refresh(new_processing)
        
        # Prepare response data
        response_data = ProcessingData(
            processing_id=new_processing.id,
            user_id=current_user.id,
            output_type=new_processing.output_type,
            refinements=new_processing.refinements,
            timestamp=new_processing.timestamp,
            status=new_processing.status,
            created_at=new_processing.created_at,
            updated_at=new_processing.updated_at
        )
        
        return ProcessingResponse(
            success=True,
            message="Processing request submitted successfully",
            data=response_data
        )
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create processing request: {str(e)}"
        )


@router.get("/", response_model=ProcessingStatusResponse)
async def get_processing_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get all processing requests for the current user.
    """
    processings = db.query(Processing).filter(Processing.user_id == current_user.id).order_by(Processing.created_at.desc()).all()
    
    if not processings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No processing requests found"
        )
    
    # Return the most recent processing request
    latest_processing = processings[0]
    
    response_data = ProcessingStatusData(
        processing_id=latest_processing.id,
        user_id=current_user.id,
        output_type=latest_processing.output_type,
        refinements=latest_processing.refinements,
        timestamp=latest_processing.timestamp,
        status=latest_processing.status,
        result=latest_processing.result,
        created_at=latest_processing.created_at,
        updated_at=latest_processing.updated_at
    )
    
    return ProcessingStatusResponse(
        success=True,
        message="Processing requests retrieved successfully",
        data=response_data
    )


@router.get("/{processing_id}", response_model=ProcessingStatusResponse)
async def get_processing_request(
    processing_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific processing request by ID for the current user.
    """
    processing = db.query(Processing).filter(
        Processing.id == processing_id,
        Processing.user_id == current_user.id
    ).first()
    
    if not processing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processing request not found"
        )
    
    response_data = ProcessingStatusData(
        processing_id=processing.id,
        user_id=current_user.id,
        output_type=processing.output_type,
        refinements=processing.refinements,
        timestamp=processing.timestamp,
        status=processing.status,
        result=processing.result,
        created_at=processing.created_at,
        updated_at=processing.updated_at
    )
    
    return ProcessingStatusResponse(
        success=True,
        message="Processing request retrieved successfully",
        data=response_data
    )


@router.get("/status/{processing_id}")
async def get_processing_status(
    processing_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the status of a specific processing request.
    """
    processing = db.query(Processing).filter(
        Processing.id == processing_id,
        Processing.user_id == current_user.id
    ).first()
    
    if not processing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processing request not found"
        )
    
    return {
        "success": True,
        "message": "Processing status retrieved successfully",
        "data": {
            "processing_id": processing.id,
            "status": processing.status,
            "result": processing.result,
            "updated_at": processing.updated_at
        }
    }
