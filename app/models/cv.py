"""
CV Assembly Models - CV instances, sections, item selection, and export tracking
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base import Base


class SectionType(str, enum.Enum):
    """CV section type enumeration"""
    SKILLS = "skills"
    EXPERIENCE = "experience"
    PROJECTS = "projects"
    CERTIFICATIONS = "certifications"
    EDUCATION = "education"
    VOLUNTEERING = "volunteering"


class ItemType(str, enum.Enum):
    """CV section item type enumeration - polymorphic item selection"""
    SKILL = "skill"
    EXPERIENCE_BULLET = "experience_bullet"
    PROJECT = "project"
    CERTIFICATION = "certification"
    EDUCATION = "education"
    VOLUNTEERING_BULLET = "volunteering_bullet"


class ExportFormat(str, enum.Enum):
    """Export format enumeration"""
    PDF = "pdf"
    DOCX = "docx"


class CVInstance(Base):
    """
    CV instance - saved CV configuration with a name
    Example: "Java Developer – UK – Feb 2026"
    """
    __tablename__ = "cv_instances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False, index=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="cv_instances")
    sections = relationship("CVSection", back_populates="cv_instance", cascade="all, delete-orphan", order_by="CVSection.display_order")
    exports = relationship("CVExport", back_populates="cv_instance", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CVInstance(id={self.id}, name='{self.name}')>"


class CVSection(Base):
    """
    CV sections with ordering
    Each section represents a category (skills, experience, etc.)
    """
    __tablename__ = "cv_sections"

    id = Column(Integer, primary_key=True, index=True)
    cv_id = Column(Integer, ForeignKey("cv_instances.id", ondelete="CASCADE"), nullable=False)
    section_type = Column(SQLEnum(SectionType), nullable=False)
    display_order = Column(Integer, nullable=False)  # For manual reordering

    # Relationships
    cv_instance = relationship("CVInstance", back_populates="sections")
    items = relationship("CVSectionItem", back_populates="section", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<CVSection(type='{self.section_type.value}', order={self.display_order})>"


class CVSectionItem(Base):
    """
    Polymorphic item selection for CV sections
    Links to actual content items (skills, bullets, projects, etc.)
    """
    __tablename__ = "cv_section_items"

    id = Column(Integer, primary_key=True, index=True)
    cv_section_id = Column(Integer, ForeignKey("cv_sections.id", ondelete="CASCADE"), nullable=False)
    item_type = Column(SQLEnum(ItemType), nullable=False)
    item_id = Column(Integer, nullable=False)  # Foreign key to actual item (polymorphic)

    # Relationships
    section = relationship("CVSection", back_populates="items")

    def __repr__(self):
        return f"<CVSectionItem(type='{self.item_type.value}', item_id={self.item_id})>"


class CVExport(Base):
    """
    CV export history - tracks generated files
    """
    __tablename__ = "cv_exports"

    id = Column(Integer, primary_key=True, index=True)
    cv_id = Column(Integer, ForeignKey("cv_instances.id", ondelete="CASCADE"), nullable=False)
    format = Column(SQLEnum(ExportFormat), nullable=False)
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    cv_instance = relationship("CVInstance", back_populates="exports")

    def __repr__(self):
        return f"<CVExport(format='{self.format.value}', file='{self.file_path}')>"
