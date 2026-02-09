"""
Authentication API Router
"""
from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.core.auth import (
    hash_password,
    authenticate_user,
    create_access_token,
    get_current_user
)
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES
from app.db.session import get_db
from app.models.user import User


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


# Request/Response Schemas
class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, description="Password must be at least 8 characters")
    full_name: str = Field(min_length=1, description="Full name is required")
    mobile_number: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    mobile_number: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/signup", response_model=APIResponse)
async def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """
    Register a new user
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    
    if existing_user:
        return {
            "success": False,
            "error": "Email already registered",
            "data": None
        }
    
    # Create new user
    try:
        new_user = User(
            email=request.email,
            password_hash=hash_password(request.password),
            full_name=request.full_name,
            mobile_number=request.mobile_number,
            is_active=True,
            is_verified=False
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Generate JWT token
        access_token = create_access_token(
            data={"sub": new_user.id, "email": new_user.email}
        )
        
        return {
            "success": True,
            "data": {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": new_user.id,
                    "email": new_user.email,
                    "full_name": new_user.full_name,
                    "mobile_number": new_user.mobile_number
                }
            },
            "message": "User created successfully"
        }
    
    except Exception as e:
        db.rollback()
        return {
            "success": False,
            "error": f"Failed to create user: {str(e)}",
            "data": None
        }


@router.post("/login", response_model=APIResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login and get JWT token
    """
    user = authenticate_user(db, request.email, request.password)
    
    if not user:
        return {
            "success": False,
            "error": "Incorrect email or password",
            "data": None
        }
    
    # Generate JWT token
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email}
    )
    
    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "mobile_number": user.mobile_number
            }
        },
        "message": "Login successful"
    }


@router.get("/me", response_model=APIResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user information
    """
    return {
        "success": True,
        "data": {
            "id": current_user.id,
            "email": current_user.email,
            "full_name": current_user.full_name,
            "mobile_number": current_user.mobile_number,
            "is_verified": current_user.is_verified
        },
        "message": None
    }
