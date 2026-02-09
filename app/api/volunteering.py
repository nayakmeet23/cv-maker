"""
Volunteering Management API
Endpoints for volunteering CRUD operations and bullets management
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from app.db.session import get_db
from app.models.volunteering import Volunteering, VolunteeringBullet, VolunteeringBulletTag, VolunteeringType
from app.models.skill import Skill
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Volunteering"])


# Pydantic schemas
class VolunteeringCreate(BaseModel):
    organization: str
    role_title: str
    volunteering_type: VolunteeringType
    location: Optional[str] = None
    start_date: date
    end_date: Optional[date] = None
    summary: Optional[str] = None


class VolunteeringBulletCreate(BaseModel):
    bullet_text: str
    skill_ids: Optional[List[int]] = []
    tags: Optional[List[str]] = []


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/volunteering", response_model=APIResponse)
def create_volunteering(
    vol_data: VolunteeringCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new volunteering entry
    """
    volunteering = Volunteering(**vol_data.dict(), user_id=current_user.id)
    db.add(volunteering)
    db.commit()
    db.refresh(volunteering)
    
    return APIResponse(
        success=True,
        data={
            "id": volunteering.id,
            "organization": volunteering.organization,
            "role_title": volunteering.role_title,
            "volunteering_type": volunteering.volunteering_type.value,
            "location": volunteering.location,
            "start_date": str(volunteering.start_date),
            "end_date": str(volunteering.end_date) if volunteering.end_date else None,
            "summary": volunteering.summary,
            "is_active": volunteering.is_active
        },
        message="Volunteering created successfully"
    )


@router.get("/volunteering", response_model=APIResponse)
def list_volunteering(
    active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all volunteering entries with bullets
    """
    query = db.query(Volunteering).filter(Volunteering.user_id == current_user.id)
    
    if active is not None:
        query = query.filter(Volunteering.is_active == (1 if active else 0))
    
    volunteerings = query.all()
    
    vol_data = []
    for vol in volunteerings:
        bullets_data = [
            {
                "id": bullet.id,
                "bullet_text": bullet.bullet_text,
                "is_active": bullet.is_active,
                "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
                "tags": [tag.tag for tag in bullet.tags]
            }
            for bullet in vol.bullets
        ]
        
        vol_data.append({
            "id": vol.id,
            "organization": vol.organization,
            "role_title": vol.role_title,
            "volunteering_type": vol.volunteering_type.value,
            "location": vol.location,
            "start_date": str(vol.start_date),
            "end_date": str(vol.end_date) if vol.end_date else None,
            "summary": vol.summary,
            "is_active": vol.is_active,
            "bullets": bullets_data
        })
    
    return APIResponse(success=True, data=vol_data)


@router.put("/volunteering/{volunteering_id}", response_model=APIResponse)
def update_volunteering(
    volunteering_id: int,
    vol_data: VolunteeringCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a volunteering entry
    """
    vol = db.query(Volunteering).filter(
        Volunteering.id == volunteering_id,
        Volunteering.user_id == current_user.id
    ).first()
    
    if not vol:
        return APIResponse(
            success=False,
            error=f"Volunteering with ID {volunteering_id} not found"
        )
    
    # Update fields
    for key, value in vol_data.dict().items():
        setattr(vol, key, value)
    
    db.commit()
    db.refresh(vol)
    
    # Return updated data with bullets
    bullets_data = [
        {
            "id": bullet.id,
            "bullet_text": bullet.bullet_text,
            "is_active": bullet.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
            "tags": [tag.tag for tag in bullet.tags]
        }
        for bullet in vol.bullets
    ]
    
    return APIResponse(
        success=True,
        data={
            "id": vol.id,
            "organization": vol.organization,
            "role_title": vol.role_title,
            "volunteering_type": vol.volunteering_type.value,
            "location": vol.location,
            "start_date": str(vol.start_date),
            "end_date": str(vol.end_date) if vol.end_date else None,
            "summary": vol.summary,
            "is_active": vol.is_active,
            "bullets": bullets_data
        },
        message="Volunteering updated successfully"
    )


@router.post("/volunteering/{volunteering_id}/bullets", response_model=APIResponse)
def add_volunteering_bullet(
    volunteering_id: int,
    bullet_data: VolunteeringBulletCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a bullet point to a volunteering entry
    """
    # Check if volunteering exists and belongs to user
    vol = db.query(Volunteering).filter(
        Volunteering.id == volunteering_id,
        Volunteering.user_id == current_user.id
    ).first()
    if not vol:
        return APIResponse(
            success=False,
            error=f"Volunteering with ID {volunteering_id} not found"
        )
    
    # Create bullet
    bullet = VolunteeringBullet(
        volunteering_id=volunteering_id,
        bullet_text=bullet_data.bullet_text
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
        tag = VolunteeringBulletTag(bullet_id=bullet.id, tag=tag_name)
        db.add(tag)
    
    db.commit()
    db.refresh(bullet)
    
    return APIResponse(
        success=True,
        data={
            "id": bullet.id,
            "bullet_text": bullet.bullet_text,
            "is_active": bullet.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in bullet.skills],
            "tags": [tag.tag for tag in bullet.tags]
        },
        message="Bullet added successfully"
    )


@router.delete("/volunteering/{volunteering_id}", response_model=APIResponse)
def delete_volunteering(
    volunteering_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a volunteering entry (cascades to bullets)
    """
    vol = db.query(Volunteering).filter(
        Volunteering.id == volunteering_id,
        Volunteering.user_id == current_user.id
    ).first()
    
    if not vol:
        return APIResponse(
            success=False,
            error=f"Volunteering with ID {volunteering_id} not found"
        )
    
    db.delete(vol)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Volunteering deleted successfully"
    )
