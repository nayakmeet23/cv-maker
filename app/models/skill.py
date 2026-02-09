"""
Skill Models - Technical and soft skills with categorization
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base import Base


class SkillCategory(str, enum.Enum):
    """Skill category enumeration"""
    PROGRAMMING_LANGUAGE = "programming_language"
    FRAMEWORK = "framework"
    TOOL = "tool"
    DATABASE = "database"
    SOFT_SKILL = "soft_skill"


class ProficiencyLevel(str, enum.Enum):
    """Proficiency level enumeration"""
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class Skill(Base):
    """
    Skills with categorization and proficiency tracking
    """
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False, index=True)
    category = Column(SQLEnum(SkillCategory), nullable=False)
    proficiency_level = Column(SQLEnum(ProficiencyLevel), nullable=False)
    is_active = Column(Integer, default=1, nullable=False)  # 1 = active, 0 = inactive
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="skills")
    tags = relationship("SkillTag", back_populates="skill", cascade="all, delete-orphan") # Reverted secondary and back_populates to original as skill_skill_tag is not defined and instruction was specific to user_id

    def __repr__(self):
        return f"<Skill(name='{self.name}', category='{self.category.value}', level='{self.proficiency_level.value}')>"


class SkillTag(Base):
    """
    Tags for skills - many-to-one relationship with skills
    """
    __tablename__ = "skill_tags"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String, nullable=False, index=True)

    # Relationships
    skill = relationship("Skill", back_populates="tags")

    def __repr__(self):
        return f"<SkillTag(tag='{self.tag}')>"
