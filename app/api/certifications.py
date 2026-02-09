"""
Certifications Management API
Endpoints for certifications CRUD operations
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.session import get_db
from app.models.certification import Certification
from app.models.skill import Skill
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Certifications"])


# Pydantic schemas
class CertificationCreate(BaseModel):
    name: str
    issuer: str
    year: int
    credential_url: Optional[str] = None
    skill_ids: Optional[List[int]] = []


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/certifications", response_model=APIResponse)
def create_certification(
    cert_data: CertificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new certification
    """
    # Create certification
    cert = Certification(
        name=cert_data.name,
        issuer=cert_data.issuer,
        year=cert_data.year,
        credential_url=cert_data.credential_url,
        user_id=current_user.id
    )
    db.add(cert)
    db.flush()
    
    # Add skill associations (only user's skills)
    if cert_data.skill_ids:
        skills = db.query(Skill).filter(
            Skill.id.in_(cert_data.skill_ids),
            Skill.user_id == current_user.id
        ).all()
        cert.skills.extend(skills)
    
    db.commit()
    db.refresh(cert)
    
    return APIResponse(
        success=True,
        data={
            "id": cert.id,
            "name": cert.name,
            "issuer": cert.issuer,
            "year": cert.year,
            "credential_url": cert.credential_url,
            "is_active": cert.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in cert.skills]
        },
        message="Certification created successfully"
    )


@router.get("/certifications", response_model=APIResponse)
def list_certifications(
    active: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all certifications
    """
    query = db.query(Certification).filter(Certification.user_id == current_user.id)
    
    if active is not None:
        query = query.filter(Certification.is_active == (1 if active else 0))
    
    certs = query.all()
    
    certs_data = [
        {
            "id": cert.id,
            "name": cert.name,
            "issuer": cert.issuer,
            "year": cert.year,
            "credential_url": cert.credential_url,
            "is_active": cert.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in cert.skills]
        }
        for cert in certs
    ]
    
    return APIResponse(success=True, data=certs_data)


@router.get("/certifications/{cert_id}", response_model=APIResponse)
def get_certification(
    cert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific certification
    """
    cert = db.query(Certification).filter(
        Certification.id == cert_id,
        Certification.user_id == current_user.id
    ).first()
    
    if not cert:
        return APIResponse(
            success=False,
            error=f"Certification with ID {cert_id} not found"
        )
    
    return APIResponse(
        success=True,
        data={
            "id": cert.id,
            "name": cert.name,
            "issuer": cert.issuer,
            "year": cert.year,
            "credential_url": cert.credential_url,
            "is_active": cert.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in cert.skills]
        }
    )


@router.put("/certifications/{cert_id}", response_model=APIResponse)
def update_certification(
    cert_id: int,
    cert_data: CertificationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update an existing certification
    """
    cert = db.query(Certification).filter(
        Certification.id == cert_id,
        Certification.user_id == current_user.id
    ).first()
    
    if not cert:
        return APIResponse(
            success=False,
            error=f"Certification with ID {cert_id} not found"
        )
    
    # Update fields
    cert.name = cert_data.name
    cert.issuer = cert_data.issuer
    cert.year = cert_data.year
    cert.credential_url = cert_data.credential_url
    
    # Update skills
    if cert_data.skill_ids:
        cert.skills = db.query(Skill).filter(Skill.id.in_(cert_data.skill_ids)).all()
    else:
        cert.skills = []
    
    db.commit()
    db.refresh(cert)
    
    return APIResponse(
        success=True,
        message="Certification updated successfully",
        data={
            "id": cert.id,
            "name": cert.name,
            "issuer": cert.issuer,
            "year": cert.year,
            "credential_url": cert.credential_url
        }
    )


@router.delete("/certifications/{cert_id}", response_model=APIResponse)
def delete_certification(
    cert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a certification
    """
    cert = db.query(Certification).filter(
        Certification.id == cert_id,
        Certification.user_id == current_user.id
    ).first()
    
    if not cert:
        return APIResponse(
            success=False,
            error=f"Certification with ID {cert_id} not found"
        )
    
    db.delete(cert)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Certification deleted successfully"
    )
