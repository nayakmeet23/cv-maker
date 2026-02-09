"""
Dashboard API - Stats and Progress Tracking
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.db.session import get_db
from app.core.auth import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.models.skill import Skill
from app.models.experience import Experience
from app.models.project import Project
from app.models.education import Education
from app.models.certification import Certification
from app.models.volunteering import Volunteering

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


class SectionStats(BaseModel):
    items_count: int
    completion: int
    is_complete: bool


class DashboardStats(BaseModel):
    overall_completion: int
    profile: SectionStats
    experience: SectionStats
    skills: SectionStats
    education: SectionStats


class APIResponse(BaseModel):
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None


@router.get("/stats", response_model=APIResponse)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get dashboard statistics for the current user
    """
    try:
        # Profile stats
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        profile_completion = 0
        if profile:
            # Calculate profile completion based on filled fields
            required_fields = [profile.full_name, profile.email]
            optional_fields = [profile.phone, profile.location, profile.linkedin_url, profile.portfolio_url]
            filled_required = sum(1 for f in required_fields if f)
            filled_optional = sum(1 for f in optional_fields if f)
            
            if len(required_fields) == filled_required:
                profile_completion = 50 + (filled_optional / len(optional_fields) * 50)
            else:
                profile_completion = (filled_required / len(required_fields) * 50)
        
        profile_stats = SectionStats(
            items_count=1 if profile else 0,
            completion=int(profile_completion),
            is_complete=profile_completion == 100
        )

        # Experience stats (includes experience + projects + volunteering)
        experience_count = db.query(Experience).filter(Experience.user_id == current_user.id).count()
        projects_count = db.query(Project).filter(Project.user_id == current_user.id).count()
        volunteering_count = db.query(Volunteering).filter(Volunteering.user_id == current_user.id).count()
        
        total_experience = experience_count + projects_count + volunteering_count
        # Consider complete if at least 3 total items
        experience_completion = min(100, (total_experience / 3) * 100)
        
        experience_stats = SectionStats(
            items_count=total_experience,
            completion=int(experience_completion),
            is_complete=total_experience >= 3
        )

        # Skills stats
        skills_count = db.query(Skill).filter(
            Skill.user_id == current_user.id,
            Skill.is_active == 1
        ).count()
        # Consider complete if at least 5 skills
        skills_completion = min(100, (skills_count / 5) * 100)
        
        skills_stats = SectionStats(
            items_count=skills_count,
            completion=int(skills_completion),
            is_complete=skills_count >= 5
        )

        # Education stats
        education_count = db.query(Education).filter(Education.user_id == current_user.id).count()
        certs_count = db.query(Certification).filter(Certification.user_id == current_user.id).count()
        
        total_education = education_count + certs_count
        # Consider complete if at least 1 education entry
        education_completion = min(100, (total_education / 1) * 100)
        
        education_stats = SectionStats(
            items_count=total_education,
            completion=int(education_completion),
            is_complete=total_education >= 1
        )

        # Overall completion (average of all sections)
        overall_completion = int(
            (profile_completion + experience_completion + skills_completion + education_completion) / 4
        )

        dashboard_data = DashboardStats(
            overall_completion=overall_completion,
            profile=profile_stats,
            experience=experience_stats,
            skills=skills_stats,
            education=education_stats
        )

        return APIResponse(
            success=True,
            data=dashboard_data.dict()
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        return APIResponse(
            success=False,
            error=f"Error fetching dashboard stats: {str(e)}"
        )
