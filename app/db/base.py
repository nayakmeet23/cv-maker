"""
SQLAlchemy Base Configuration
Declarative base and common mixins for all models
"""

from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, DateTime
from datetime import datetime

# Create declarative base
Base = declarative_base()


class TimestampMixin:
    """
    Mixin to add timestamp fields to models
    """
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class ActiveMixin:
    """
    Mixin to add active/inactive flag for soft filtering
    """
    is_active = Column(Integer, default=1, nullable=False)  # 1 = active, 0 = inactive
