"""
Project Models - Academic, personal, and professional projects
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base import Base


class ProjectType(str, enum.Enum):
    """Project type enumeration"""
    ACADEMIC = "Academic"
    PERSONAL = "Personal"
    PROFESSIONAL = "Professional"


class Project(Base):
    """
    Projects as reusable CV assets
    """
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String, nullable=False)
    project_type = Column(SQLEnum(ProjectType), nullable=False)
    description = Column(String, nullable=False)
    outcome = Column(String, nullable=True)  # Impact or results
    is_active = Column(Integer, default=1, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="projects")
    skills = relationship("Skill", secondary="project_skills", backref="projects")
    tags = relationship("ProjectTag", back_populates="project", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Project(title='{self.title}', type='{self.project_type.value}')>"


# Association table for projects and skills (many-to-many)
project_skills = Table(
    "project_skills",
    Base.metadata,
    Column("project_id", Integer, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
)


class ProjectTag(Base):
    """
    Tags for projects
    """
    __tablename__ = "project_tags"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String, nullable=False, index=True)

    # Relationships
    project = relationship("Project", back_populates="tags")

    def __repr__(self):
        return f"<ProjectTag(tag='{self.tag}')>"
