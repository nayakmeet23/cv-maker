"""
Experience Models - Work experience with individually selectable bullets
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, Enum as SQLEnum, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base import Base


class EmploymentType(str, enum.Enum):
    """Employment type enumeration"""
    INTERNSHIP = "Internship"
    PART_TIME = "Part-time"
    FULL_TIME = "Full-time"
    VOLUNTEER = "Volunteer"


class Experience(Base):
    """
    Professional work experience entries
    """
    __tablename__ = "experience"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    organization = Column(String, nullable=False)
    job_title = Column(String, nullable=False)
    employment_type = Column(SQLEnum(EmploymentType), nullable=False)
    location = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)  # NULL = current position
    summary = Column(String, nullable=True)  # High-level description
    is_active = Column(Integer, default=1, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="experiences")
    bullets = relationship("ExperienceBullet", back_populates="experience", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Experience(organization='{self.organization}', title='{self.job_title}')>"


class ExperienceBullet(Base):
    """
    Individual bullet points for experience - each is independently selectable
    """
    __tablename__ = "experience_bullets"

    id = Column(Integer, primary_key=True, index=True)
    experience_id = Column(Integer, ForeignKey("experience.id", ondelete="CASCADE"), nullable=False)
    bullet_text = Column(String, nullable=False)
    priority = Column(Integer, nullable=True)  # Optional priority for ordering
    is_active = Column(Integer, default=1, nullable=False)

    # Relationships
    experience = relationship("Experience", back_populates="bullets")
    skills = relationship("Skill", secondary="experience_bullet_skills", backref="experience_bullets")
    tags = relationship("ExperienceBulletTag", back_populates="bullet", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ExperienceBullet(id={self.id}, text='{self.bullet_text[:50]}...')>"


# Association table for experience bullets and skills (many-to-many)
experience_bullet_skills = Table(
    "experience_bullet_skills",
    Base.metadata,
    Column("bullet_id", Integer, ForeignKey("experience_bullets.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
)


class ExperienceBulletTag(Base):
    """
    Tags for experience bullets
    """
    __tablename__ = "experience_bullet_tags"

    id = Column(Integer, primary_key=True, index=True)
    bullet_id = Column(Integer, ForeignKey("experience_bullets.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String, nullable=False, index=True)

    # Relationships
    bullet = relationship("ExperienceBullet", back_populates="tags")

    def __repr__(self):
        return f"<ExperienceBulletTag(tag='{self.tag}')>"
