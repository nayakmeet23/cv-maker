from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.models.skill import Skill
from app.models.experience import Experience
from app.models.project import Project
from app.models.certification import Certification
from app.models.education import Education
from app.models.volunteering import Volunteering
from app.services.pdf_generator import ModernCV
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
from io import BytesIO

router = APIRouter(prefix="/api/v1/cv-builder", tags=["CV Builder"])

class APIResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    error: Optional[str] = None

@router.get("/data", response_model=APIResponse)
def get_all_cv_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fetch ALL user data for the CV Builder UI
    """
    try:
        # 1. Profile
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        profile_data = {}
        if profile:
            profile_data = {
                "full_name": profile.full_name,
                "email": profile.email,
                "phone": profile.phone,
                "location": profile.location,
                "linkedin_url": profile.linkedin_url,
                "website_url": profile.portfolio_url, # user.portfolio_url -> website_url mapping
                "bio": "" # No bio in model
            }

        # 2. Skills
        skills = db.query(Skill).filter(Skill.user_id == current_user.id).all()
        skills_data = [
            {
                "id": s.id,
                "name": s.name,
                "category": s.category,
                "proficiency": s.proficiency_level,
                "is_active": s.is_active
            } 
            for s in skills
        ]

        # 3. Experience
        experiences = db.query(Experience).filter(Experience.user_id == current_user.id).order_by(Experience.start_date.desc()).all()
        experience_data = []
        for exp in experiences:
            # Handle lazy loading safely
            bullets = [b.bullet_text for b in exp.bullets if b.is_active]
            
            # employment_type might be string or Enum depending on SQLite storage
            emp_type = exp.employment_type
            if hasattr(emp_type, 'value'):
                emp_type = emp_type.value
            
            experience_data.append({
                "id": exp.id,
                "role": exp.job_title, # FIXED: job_title not role
                "company": exp.organization, # FIXED: organization not company
                "location": exp.location,
                "start_date": str(exp.start_date),
                "end_date": str(exp.end_date) if exp.end_date else "Present",
                "summary": exp.summary,
                "description_bullets": bullets,
                "is_active": True
            })

        # 4. Projects
        projects = db.query(Project).filter(Project.user_id == current_user.id).all()
        project_data = []
        for proj in projects:
            # Get project type
            proj_type = proj.project_type
            if hasattr(proj_type, 'value'):
                proj_type = proj_type.value
            
            # Get technologies from skills relationship
            technologies = [skill.name for skill in proj.skills]
            
            project_data.append({
                "id": proj.id,
                "title": proj.title,
                "role": proj_type,  # Using project_type as role
                "link": "",  # No link field in model
                "technologies": ", ".join(technologies) if technologies else "",
                "description": proj.description,
                "highlights": [proj.outcome] if proj.outcome else ([proj.description] if proj.description else []),
                "is_active": proj.is_active == 1
            })

        # 5. Education
        educations = db.query(Education).filter(Education.user_id == current_user.id).order_by(Education.start_year.desc()).all()
        education_data = []
        for edu in educations:
            education_data.append({
                "id": edu.id,
                "degree": edu.degree,
                "field_of_study": edu.field_of_study,
                "institution": edu.institution,
                "location": edu.location,
                "start_year": str(edu.start_year),
                "end_year": str(edu.end_year),
                "grade": edu.grade,
                "is_active": True
            })
            
        # 6. Certifications
        certs = db.query(Certification).filter(Certification.user_id == current_user.id).all()
        cert_data = []
        for c in certs:
            cert_data.append({
                "id": c.id,
                "name": c.name,
                "issuer": c.issuer,
                "date": str(c.year),  # Fixed: year not issue_date
                "link": c.credential_url or "",  # Fixed: credential_url not url
                "is_active": c.is_active == 1
            })

        # 7. Volunteering
        vols = db.query(Volunteering).filter(Volunteering.user_id == current_user.id).all()
        vol_data = []
        for v in vols:
            bullets = [b.bullet_text for b in v.bullets if b.is_active]
            vol_data.append({
                "id": v.id,
                "organization": v.organization,
                "role": v.role_title,
                "location": v.location,
                "start_date": str(v.start_date),
                "end_date": str(v.end_date) if v.end_date else "Present",
                "summary": v.summary,
                "bullets": bullets,
                "is_active": v.is_active
            })

        return APIResponse(
            success=True,
            data={
                "profile": profile_data,
                "skills": skills_data,
                "experience": experience_data,
                "projects": project_data,
                "education": education_data,
                "certifications": cert_data,
                "volunteering": vol_data
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return APIResponse(
            success=False,
            error=f"Error fetching data: {str(e)}"
        )

@router.post("/generate-pdf")
def generate_pdf(
    cv_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """
    Generate PDF from valid JSON data
    """
    try:
        buffer = BytesIO()
        template_name = cv_data.get('template', 'professional')
        cv = ModernCV(buffer, template_name=template_name)
        cv.generate(cv_data)
        
        pdf_content = buffer.getvalue()
        buffer.close()
        
        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=resume_{current_user.id}.pdf"
            }
        )
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
