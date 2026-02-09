"""
Education Models - Academic background with optional coursework
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Education(Base):
    """
    Academic education entries (UK CV format)
    """
    __tablename__ = "education"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    degree = Column(String, nullable=False)
    field_of_study = Column(String, nullable=False)
    institution = Column(String, nullable=False)
    location = Column(String, nullable=False)
    start_year = Column(Integer, nullable=False)
    end_year = Column(Integer, nullable=False)
    grade = Column(String, nullable=True)  # Grade or classification
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="education")
    courses = relationship("EducationCourse", back_populates="education", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Education(degree='{self.degree}', institution='{self.institution}')>"


class EducationCourse(Base):
    """
    Relevant coursework for education entries - individually selectable
    """
    __tablename__ = "education_courses"

    id = Column(Integer, primary_key=True, index=True)
    education_id = Column(Integer, ForeignKey("education.id", ondelete="CASCADE"), nullable=False)
    course_name = Column(String, nullable=False)
    is_active = Column(Integer, default=1, nullable=False)

    # Relationships
    education = relationship("Education", back_populates="courses")

    def __repr__(self):
        return f"<EducationCourse(course='{self.course_name}')>"
