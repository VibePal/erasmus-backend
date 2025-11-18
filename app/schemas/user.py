from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional


class SignUpRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")
    confirmPassword: str = Field(..., min_length=1, description="Confirm password must match password")
    name: str = Field(..., min_length=2, description="Name must be at least 2 characters")
    channelName: str = Field(..., min_length=2, description="Channel name must be at least 2 characters")
    
    @field_validator('confirmPassword')
    @classmethod
    def passwords_match(cls, v, info):
        if 'password' in info.data and v != info.data['password']:
            raise ValueError('Passwords do not match')
        return v


class SignInRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, description="Password is required")


class UserResponse(BaseModel):
    id: int
    email: str
    name: str
    channel_name: str
    is_active: bool
    onboarding_completed: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class SignUpResponse(BaseModel):
    message: str
    user: UserResponse
    access_token: str
    token_type: str = "bearer"


class SignInResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

