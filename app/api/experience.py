"""
Experience Management API
Endpoints for experience CRUD operations and bullets management
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from app.db.session import get_db
from app.models.experience import Experience, ExperienceBullet, ExperienceBulletTag, EmploymentType
from app.models.skill import Skill
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Experience"])


# Pydantic schemas
class ExperienceCreate(BaseModel):
    organization: str
    job_title: str
    employment_type: EmploymentType
    location: str
    start_date: date
    end_date: Optional[date] = None
    summary: Optional[str] = None


class ExperienceBulletCreate(BaseModel):
    bullet_text: str
    skill_ids: Optional[List[int]] = []
    tags: Optional[List[str]] = []
    priority: Optional[int] = None


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/experience", response_model=APIResponse)
def create_experience(
    exp_data: ExperienceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new experience entry
    """
    experience = Experience(**exp_data.dict(), user_id=current_user.id)
    db.add(experience)
    db.commit()
    db.refresh(experience)
    
    return APIResponse(
        success=True,
        data={
            "id": experience.id,
            "organization": experience.organization,
            "job_title": experience.job_title,
            "employment_type": experience.employment_type.value,
            "location": experience.location,
            "start_date": str(experience.start_date),
            "end_date": str(experience.end_date) if experience.end_date else None,
            "summary": experience.summary,
            "is_active": experience.is_active
        },
        message="Experience created successfully"
    )


@router.get("/experience", response_model=APIResponse)
def list_experience(
    active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all experience entries with bullets
    """
    query = db.query(Experience).filter(Experience.user_id == current_user.id)
    
    if active is not None:
        query = query.filter(Experience.is_active == (1 if active else 0))
    
    experiences = query.all()
    
    exp_data = []
    for exp in experiences:
        bullets_data = [
            {
                "id": bullet.id,
                "bullet_text": bullet.bullet_text,
                "priority": bullet.priority,
                "is_active": bullet.is_active,
                "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
                "tags": [tag.tag for tag in bullet.tags]
            }
            for bullet in exp.bullets
        ]
        
        exp_data.append({
            "id": exp.id,
            "organization": exp.organization,
            "job_title": exp.job_title,
            "employment_type": exp.employment_type.value,
            "location": exp.location,
            "start_date": str(exp.start_date),
            "end_date": str(exp.end_date) if exp.end_date else None,
            "summary": exp.summary,
            "is_active": exp.is_active,
            "bullets": bullets_data
        })
    
    return APIResponse(success=True, data=exp_data)


@router.get("/experience/{experience_id}", response_model=APIResponse)
def get_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific experience with bullets
    """
    exp = db.query(Experience).filter(
        Experience.id == experience_id,
        Experience.user_id == current_user.id
    ).first()
    
    if not exp:
        return APIResponse(
            success=False,
            error=f"Experience with ID {experience_id} not found"
        )
    
    bullets_data = [
        {
            "id": bullet.id,
            "bullet_text": bullet.bullet_text,
            "priority": bullet.priority,
            "is_active": bullet.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
            "tags": [tag.tag for tag in bullet.tags]
        }
        for bullet in exp.bullets
    ]
    
    return APIResponse(
        success=True,
        data={
            "id": exp.id,
            "organization": exp.organization,
            "job_title": exp.job_title,
            "employment_type": exp.employment_type.value,
            "location": exp.location,
            "start_date": str(exp.start_date),
            "end_date": str(exp.end_date) if exp.end_date else None,
            "summary": exp.summary,
            "is_active": exp.is_active,
            "bullets": bullets_data
        }
    )


@router.put("/experience/{experience_id}", response_model=APIResponse)
def update_experience(
    experience_id: int,
    exp_data: ExperienceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update an existing experience entry
    """
    exp = db.query(Experience).filter(
        Experience.id == experience_id,
        Experience.user_id == current_user.id
    ).first()
    
    if not exp:
        return APIResponse(
            success=False,
            error=f"Experience with ID {experience_id} not found"
        )
    
    # Update fields
    exp.organization = exp_data.organization
    exp.job_title = exp_data.job_title
    exp.employment_type = exp_data.employment_type
    exp.location = exp_data.location
    exp.start_date = exp_data.start_date
    exp.end_date = exp_data.end_date
    exp.summary = exp_data.summary
    
    db.commit()
    db.refresh(exp)
    
    return APIResponse(
        success=True,
        message="Experience updated successfully",
        data={
            "id": exp.id,
            "organization": exp.organization,
            "job_title": exp.job_title,
            "employment_type": exp.employment_type.value,
            "location": exp.location,
            "start_date": str(exp.start_date),
            "end_date": str(exp.end_date) if exp.end_date else None,
            "summary": exp.summary
        }
    )


@router.post("/experience/{experience_id}/bullets", response_model=APIResponse)
def add_experience_bullet(
    experience_id: int,
    bullet_data: ExperienceBulletCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a bullet point to an experience
    """
    # Check if experience exists and belongs to user
    exp = db.query(Experience).filter(
        Experience.id == experience_id,
        Experience.user_id == current_user.id
    ).first()
    if not exp:
        return APIResponse(
            success=False,
            error=f"Experience with ID {experience_id} not found"
        )
    
    # Create bullet
    bullet = ExperienceBullet(
        experience_id=experience_id,
        bullet_text=bullet_data.bullet_text,
        priority=bullet_data.priority
    )
    db.add(bullet)
    db.flush()
    
    # Add skill associations (only user's skills)
    if bullet_data.skill_ids:
        skills = db.query(Skill).filter(
            Skill.id.in_(bullet_data.skill_ids),
            Skill.user_id == current_user.id
        ).all()
        bullet.skills.extend(skills)
    
    # Add tags
    for tag_name in bullet_data.tags:
        tag = ExperienceBulletTag(bullet_id=bullet.id, tag=tag_name)
        db.add(tag)
    
    db.commit()
    db.refresh(bullet)
    
    return APIResponse(
        success=True,
        data={
            "id": bullet.id,
            "bullet_text": bullet.bullet_text,
            "priority": bullet.priority,
            "is_active": bullet.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
            "tags": [tag.tag for tag in bullet.tags]
        },
        message="Bullet added successfully"
    )


@router.patch("/experience/bullets/{bullet_id}/status", response_model=APIResponse)
def toggle_bullet_status(
    bullet_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Activate or deactivate an experience bullet
    """
    bullet = db.query(ExperienceBullet).join(Experience).filter(
        ExperienceBullet.id == bullet_id,
        Experience.user_id == current_user.id
    ).first()
    
    if not bullet:
        return APIResponse(
            success=False,
            error=f"Bullet with ID {bullet_id} not found"
        )
    
    bullet.is_active = 1 if is_active else 0
    db.commit()
    
    return APIResponse(
        success=True,
        data={"id": bullet.id, "is_active": bullet.is_active},
        message=f"Bullet {'activated' if is_active else 'deactivated'} successfully"
    )


@router.delete("/experience/{experience_id}", response_model=APIResponse)
def delete_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete an experience entry (cascades to bullets)
    """
    exp = db.query(Experience).filter(
        Experience.id == experience_id,
        Experience.user_id == current_user.id
    ).first()
    
    if not exp:
        return APIResponse(
            success=False,
            error=f"Experience with ID {experience_id} not found"
        )
    
    db.delete(exp)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Experience deleted successfully"
    )
