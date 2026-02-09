"""
CV Assembly API
Endpoints for creating CV instances, managing sections, and selecting items
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.session import get_db
from app.models.cv import CVInstance, CVSection, CVSectionItem, SectionType, ItemType
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["CV Assembly"])


# Pydantic schemas
class CVCreate(BaseModel):
    name: str


class CVSectionCreate(BaseModel):
    section_type: SectionType
    display_order: int


class CVSectionItemCreate(BaseModel):
    item_type: ItemType
    item_id: int


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/cv", response_model=APIResponse)
def create_cv_instance(
    cv_data: CVCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new CV instance
    """
    cv = CVInstance(name=cv_data.name, user_id=current_user.id)
    db.add(cv)
    db.commit()
    db.refresh(cv)
    
    return APIResponse(
        success=True,
        data={
            "id": cv.id,
            "name": cv.name,
            "created_at": str(cv.created_at)
        },
        message="CV instance created successfully"
    )


@router.get("/cv", response_model=APIResponse)
def list_cv_instances(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all CV instances
    """
    cvs = db.query(CVInstance).filter(CVInstance.user_id == current_user.id).all()
    
    cv_data = [
        {
            "id": cv.id,
            "name": cv.name,
            "created_at": str(cv.created_at),
            "updated_at": str(cv.updated_at),
            "sections_count": len(cv.sections)
        }
        for cv in cvs
    ]
    
    return APIResponse(success=True, data=cv_data)


@router.get("/cv/{cv_id}", response_model=APIResponse)
def get_cv_configuration(
    cv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get complete CV configuration with sections and items
    """
    cv = db.query(CVInstance).filter(
        CVInstance.id == cv_id,
        CVInstance.user_id == current_user.id
    ).first()
    
    if not cv:
        return APIResponse(
            success=False,
            error=f"CV instance with ID {cv_id} not found"
        )
    
    # Build sections data
    sections_data = []
    for section in cv.sections:
        items_data = [
            {
                "id": item.id,
                "item_type": item.item_type.value,
                "item_id": item.item_id
            }
            for item in section.items
        ]
        
        sections_data.append({
            "id": section.id,
            "section_type": section.section_type.value,
            "display_order": section.display_order,
            "items": items_data
        })
    
    return APIResponse(
        success=True,
        data={
            "id": cv.id,
            "name": cv.name,
            "created_at": str(cv.created_at),
            "updated_at": str(cv.updated_at),
            "sections": sections_data
        }
    )


@router.post("/cv/{cv_id}/sections", response_model=APIResponse)
def add_cv_section(
    cv_id: int,
    section_data: CVSectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a section to a CV instance
    """
    # Check if CV exists and belongs to user
    cv = db.query(CVInstance).filter(
        CVInstance.id == cv_id,
        CVInstance.user_id == current_user.id
    ).first()
    if not cv:
        return APIResponse(
            success=False,
            error=f"CV instance with ID {cv_id} not found"
        )
    
    # Create section
    section = CVSection(
        cv_id=cv_id,
        section_type=section_data.section_type,
        display_order=section_data.display_order
    )
    db.add(section)
    db.commit()
    db.refresh(section)
    
    return APIResponse(
        success=True,
        data={
            "id": section.id,
            "section_type": section.section_type.value,
            "display_order": section.display_order
        },
        message="Section added successfully"
    )


@router.post("/cv/sections/{section_id}/items", response_model=APIResponse)
def add_section_item(
    section_id: int,
    item_data: CVSectionItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add an item (skill, bullet, project, etc.) to a CV section
    """
    # Check if section exists and belongs to user's CV
    section = db.query(CVSection).join(CVInstance).filter(
        CVSection.id == section_id,
        CVInstance.user_id == current_user.id
    ).first()
    if not section:
        return APIResponse(
            success=False,
            error=f"Section with ID {section_id} not found"
        )
    
    # Create item
    item = CVSectionItem(
        cv_section_id=section_id,
        item_type=item_data.item_type,
        item_id=item_data.item_id
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    return APIResponse(
        success=True,
        data={
            "id": item.id,
            "item_type": item.item_type.value,
            "item_id": item.item_id
        },
        message="Item added to section successfully"
    )


@router.delete("/cv/{cv_id}", response_model=APIResponse)
def delete_cv_instance(
    cv_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a CV instance (cascades to sections and items)
    """
    cv = db.query(CVInstance).filter(
        CVInstance.id == cv_id,
        CVInstance.user_id == current_user.id
    ).first()
    
    if not cv:
        return APIResponse(
            success=False,
            error=f"CV instance with ID {cv_id} not found"
        )
    
    db.delete(cv)
    db.commit()
    
    return APIResponse(
        success=True,
        message="CV instance deleted successfully"
    )
