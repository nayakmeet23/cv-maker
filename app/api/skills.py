"""
Skills Management API
Endpoints for skills CRUD operations and status management
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.session import get_db
from app.models.skill import Skill, SkillTag, SkillCategory, ProficiencyLevel
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Skills"])


# Pydantic schemas
class SkillCreate(BaseModel):
    name: str
    category: SkillCategory
    proficiency_level: ProficiencyLevel
    tags: Optional[List[str]] = []


class SkillUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[SkillCategory] = None
    proficiency_level: Optional[ProficiencyLevel] = None
    tags: Optional[List[str]] = None


class SkillResponse(BaseModel):
    id: int
    name: str
    category: str
    proficiency_level: str
    is_active: int
    tags: List[str]

    class Config:
        from_attributes = True


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/skills", response_model=APIResponse)
def create_skill(
    skill_data: SkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new skill for the authenticated user
    """
    # Create skill for this user
    skill = Skill(
        user_id=current_user.id,
        name=skill_data.name,
        category=skill_data.category,
        proficiency_level=skill_data.proficiency_level
    )
    db.add(skill)
    db.flush()
    
    # Add tags
    for tag_name in skill_data.tags:
        tag = SkillTag(skill_id=skill.id, tag=tag_name)
        db.add(tag)
    
    db.commit()
    db.refresh(skill)
    
    return APIResponse(
        success=True,
        data={
            "id": skill.id,
            "name": skill.name,
            "category": skill.category.value,
            "proficiency_level": skill.proficiency_level.value,
            "is_active": skill.is_active,
            "tags": [tag.tag for tag in skill.tags]
        },
        message="Skill created successfully"
    )


@router.get("/skills", response_model=APIResponse)
def list_skills(
    active: Optional[bool] = Query(None, description="Filter by active status"),
    category: Optional[SkillCategory] = Query(None, description="Filter by category"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all skills for the authenticated user with optional filtering
    """
    query = db.query(Skill).filter(Skill.user_id == current_user.id)
    
    # Apply filters
    if active is not None:
        query = query.filter(Skill.is_active == (1 if active else 0))
    
    if category:
        query = query.filter(Skill.category == category)
    
    skills = query.all()
    
    skills_data = [
        {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category.value,
            "proficiency_level": skill.proficiency_level.value,
            "is_active": skill.is_active,
            "tags": [tag.tag for tag in skill.tags]
        }
        for skill in skills
    ]
    
    return APIResponse(
        success=True,
        data=skills_data
    )


@router.get("/skills/{skill_id}", response_model=APIResponse)
def get_skill(
    skill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific skill by ID (must belong to authenticated user)
    """
    skill = db.query(Skill).filter(
        Skill.id == skill_id,
        Skill.user_id == current_user.id
    ).first()
    
    if not skill:
        return APIResponse(
            success=False,
            error=f"Skill with ID {skill_id} not found"
        )
    
    return APIResponse(
        success=True,
        data={
            "id": skill.id,
            "name": skill.name,
            "category": skill.category.value,
            "proficiency_level": skill.proficiency_level.value,
            "is_active": skill.is_active,
            "tags": [tag.tag for tag in skill.tags]
        }
    )


@router.put("/skills/{skill_id}", response_model=APIResponse)
def update_skill(
    skill_id: int,
    skill_data: SkillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update a skill (must belong to authenticated user)
    """
    skill = db.query(Skill).filter(
        Skill.id == skill_id,
        Skill.user_id == current_user.id
    ).first()
    
    if not skill:
        return APIResponse(
            success=False,
            error=f"Skill with ID {skill_id} not found"
        )
    
    # Update fields
    if skill_data.name:
        skill.name = skill_data.name
    if skill_data.category:
        skill.category = skill_data.category
    if skill_data.proficiency_level:
        skill.proficiency_level = skill_data.proficiency_level
    
    # Update tags if provided
    if skill_data.tags is not None:
        # Remove old tags
        db.query(SkillTag).filter(SkillTag.skill_id == skill_id).delete()
        # Add new tags
        for tag_name in skill_data.tags:
            tag = SkillTag(skill_id=skill.id, tag=tag_name)
            db.add(tag)
    
    db.commit()
    db.refresh(skill)
    
    return APIResponse(
        success=True,
        data={
            "id": skill.id,
            "name": skill.name,
            "category": skill.category.value,
            "proficiency_level": skill.proficiency_level.value,
            "is_active": skill.is_active,
            "tags": [tag.tag for tag in skill.tags]
        },
        message="Skill updated successfully"
    )


@router.patch("/skills/{skill_id}/status", response_model=APIResponse)
def toggle_skill_status(
    skill_id: int,
    is_active: bool,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Activate or deactivate a skill (must belong to authenticated user)
    """
    skill = db.query(Skill).filter(
        Skill.id == skill_id,
        Skill.user_id == current_user.id
    ).first()
    
    if not skill:
        return APIResponse(
            success=False,
            error=f"Skill with ID {skill_id} not found"
        )
    
    skill.is_active = 1 if is_active else 0
    db.commit()
    
    return APIResponse(
        success=True,
        data={"id": skill.id, "is_active": skill.is_active},
        message=f"Skill {'activated' if is_active else 'deactivated'} successfully"
    )


@router.delete("/skills/{skill_id}", response_model=APIResponse)
def delete_skill(
    skill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a skill (must belong to authenticated user)
    """
    skill = db.query(Skill).filter(
        Skill.id == skill_id,
        Skill.user_id == current_user.id
    ).first()
    
    if not skill:
        return APIResponse(
            success=False,
            error=f"Skill with ID {skill_id} not found"
        )
    
    db.delete(skill)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Skill deleted successfully"
    )
