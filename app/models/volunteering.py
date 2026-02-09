"""
Volunteering Models - NGO, community, and unpaid work with selectable bullets
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, Enum as SQLEnum, Table
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base import Base


class VolunteeringType(str, enum.Enum):
    """Volunteering type enumeration"""
    NGO = "NGO"
    COMMUNITY = "Community"
    ACADEMIC = "Academic"
    OPEN_SOURCE = "Open-source"


class Volunteering(Base):
    """
    Volunteering and community work as first-class CV assets
    """
    __tablename__ = "volunteering"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    organization = Column(String, nullable=False)
    role_title = Column(String, nullable=False)
    volunteering_type = Column(SQLEnum(VolunteeringType), nullable=False)
    location = Column(String, nullable=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)  # NULL = ongoing
    summary = Column(String, nullable=True)
    is_active = Column(Integer, default=1, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="volunteering")
    bullets = relationship("VolunteeringBullet", back_populates="volunteering", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Volunteering(organization='{self.organization}', role='{self.role_title}')>"


class VolunteeringBullet(Base):
    """
    Individual bullet points for volunteering - independently selectable
    """
    __tablename__ = "volunteering_bullets"

    id = Column(Integer, primary_key=True, index=True)
    volunteering_id = Column(Integer, ForeignKey("volunteering.id", ondelete="CASCADE"), nullable=False)
    bullet_text = Column(String, nullable=False)
    is_active = Column(Integer, default=1, nullable=False)

    # Relationships
    volunteering = relationship("Volunteering", back_populates="bullets")
    skills = relationship("Skill", secondary="volunteering_bullet_skills", backref="volunteering_bullets")
    tags = relationship("VolunteeringBulletTag", back_populates="bullet", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<VolunteeringBullet(id={self.id}, text='{self.bullet_text[:50]}...')>"


# Association table for volunteering bullets and skills (many-to-many)
volunteering_bullet_skills = Table(
    "volunteering_bullet_skills",
    Base.metadata,
    Column("bullet_id", Integer, ForeignKey("volunteering_bullets.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
)


class VolunteeringBulletTag(Base):
    """
    Tags for volunteering bullets
    """
    __tablename__ = "volunteering_bullet_tags"

    id = Column(Integer, primary_key=True, index=True)
    bullet_id = Column(Integer, ForeignKey("volunteering_bullets.id", ondelete="CASCADE"), nullable=False)
    tag = Column(String, nullable=False, index=True)

    # Relationships
    bullet = relationship("VolunteeringBullet", back_populates="tags")

    def __repr__(self):
        return f"<VolunteeringBulletTag(tag='{self.tag}')>"
