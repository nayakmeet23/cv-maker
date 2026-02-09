"""
Profile Management API
Endpoints for user profile CRUD operations
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.db.session import get_db
from app.models.profile import Profile
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Profile"])


# Pydantic schemas
class ProfileCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    location: str
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None


class ProfileResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    location: str
    linkedin_url: Optional[str]
    portfolio_url: Optional[str]

    class Config:
        from_attributes = True


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    message: Optional[str] = None


@router.get("/profile", response_model=APIResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get authenticated user's profile
    """
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if not profile:
        return APIResponse(
            success=True,
            data=None,
            message="No profile found. Please create one."
        )
    
    return APIResponse(
        success=True,
        data=ProfileResponse.from_orm(profile).dict()
    )


@router.put("/profile", response_model=APIResponse)
def create_or_update_profile(
    profile_data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create or update authenticated user's profile
    """
    # Check if profile exists for this user
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if profile:
        # Update existing profile
        for key, value in profile_data.dict().items():
            setattr(profile, key, value)
        message = "Profile updated successfully"
    else:
        # Create new profile for this user
        profile = Profile(**profile_data.dict(), user_id=current_user.id)
        db.add(profile)
        message = "Profile created successfully"
    
    db.commit()
    db.refresh(profile)
    
    return APIResponse(
        success=True,
        data=ProfileResponse.from_orm(profile).dict(),
        message=message
    )
