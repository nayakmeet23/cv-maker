# Models package initialization
# Import all models here to ensure they're registered with SQLAlchemy

from app.models.user import User
from app.models.profile import Profile
from app.models.skill import Skill, SkillTag, SkillCategory, ProficiencyLevel
from app.models.experience import (
    Experience,
    ExperienceBullet,
    ExperienceBulletTag,
    EmploymentType,
    experience_bullet_skills
)
from app.models.project import Project, ProjectTag, ProjectType, project_skills
from app.models.certification import Certification, certification_skills
from app.models.education import Education, EducationCourse
from app.models.volunteering import (
    Volunteering,
    VolunteeringBullet,
    VolunteeringBulletTag,
    VolunteeringType,
    volunteering_bullet_skills
)
from app.models.cv import (
    CVInstance,
    CVSection,
    CVSectionItem,
    CVExport,
    SectionType,
    ItemType,
    ExportFormat
)

__all__ = [
    # Profile
    "Profile",
    
    # Skills
    "Skill",
    "SkillTag",
    "SkillCategory",
    "ProficiencyLevel",
    
    # Experience
    "Experience",
    "ExperienceBullet",
    "ExperienceBulletTag",
    "EmploymentType",
    "experience_bullet_skills",
    
    # Projects
    "Project",
    "ProjectTag",
    "ProjectType",
    "project_skills",
    
    # Certifications
    "Certification",
    "certification_skills",
    
    # Education
    "Education",
    "EducationCourse",
    
    # Volunteering
    "Volunteering",
    "VolunteeringBullet",
    "VolunteeringBulletTag",
    "VolunteeringType",
    "volunteering_bullet_skills",
    
    # CV Assembly
    "CVInstance",
    "CVSection",
    "CVSectionItem",
    "CVExport",
    "SectionType",
    "ItemType",
    "ExportFormat",
]

