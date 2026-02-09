"""
Certification Models - Training and certifications with skill associations
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base


class Certification(Base):
    """
    Certifications and training credentials
    """
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, nullable=False)
    issuer = Column(String, nullable=False)  # Issuing organization
    year = Column(Integer, nullable=False)
    credential_url = Column(String, nullable=True)  # Optional verification link
    is_active = Column(Integer, default=1, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="certifications")
    skills = relationship("Skill", secondary="certification_skills", backref="certifications")

    def __repr__(self):
        return f"<Certification(name='{self.name}', issuer='{self.issuer}', year={self.year})>"


# Association table for certifications and skills (many-to-many)
certification_skills = Table(
    "certification_skills",
    Base.metadata,
    Column("certification_id", Integer, ForeignKey("certifications.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True)
)
