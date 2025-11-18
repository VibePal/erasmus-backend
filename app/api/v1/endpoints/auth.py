from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.schemas.user import (
    SignUpRequest, 
    SignInRequest, 
    SignUpResponse, 
    SignInResponse,
    UserResponse
)
from app.core.security import get_password_hash, verify_password, create_access_token

router = APIRouter()


@router.post("/signup", response_model=SignUpResponse, status_code=status.HTTP_201_CREATED)
def signup(user_data: SignUpRequest, db: Session = Depends(get_db)):
    """
    Create a new user account.
    
    - **email**: Valid email address (must be unique)
    - **password**: Minimum 8 characters
    - **confirmPassword**: Must match password
    - **name**: Minimum 2 characters
    - **channelName**: Minimum 2 characters
    """
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    new_user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        name=user_data.name,
        channel_name=user_data.channelName
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create access token - use user_id as sub (standard JWT practice)
    access_token = create_access_token(data={"sub": str(new_user.id), "user_id": new_user.id})
    
    return SignUpResponse(
        message="User created successfully",
        user=UserResponse.model_validate(new_user),
        access_token=access_token,
        token_type="bearer"
    )


@router.post("/signin", response_model=SignInResponse)
def signin(credentials: SignInRequest, db: Session = Depends(get_db)):
    """
    Sign in to an existing account.
    
    - **email**: Valid email address
    - **password**: User's password (minimum 1 character)
    """
    # Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Create access token - use user_id as sub (standard JWT practice)
    access_token = create_access_token(data={"sub": str(user.id), "user_id": user.id})
    
    return SignInResponse(
        message="Sign in successful",
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )

