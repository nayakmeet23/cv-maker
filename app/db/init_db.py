"""
Database Initialization Script
Creates all tables and optionally seeds initial data
"""

from app.db.session import engine
from app.db.base import Base

# Import all models to register them with SQLAlchemy
from app.models import (
    User,  # Import User model first for foreign key relationships
    Profile, Skill, SkillTag, Experience, ExperienceBullet,
    Project, Certification, Education, Volunteering,
    CVInstance, CVSection, CVSectionItem, CVExport
)


def init_db():
    """
    Initialize database by creating all tables
    """
    print("🔧 Initializing database...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database initialized successfully!")
    print(f"📊 Tables created: {len(Base.metadata.tables)}")
    print("\nTable list:")
    for table_name in sorted(Base.metadata.tables.keys()):
        print(f"  - {table_name}")


if __name__ == "__main__":
    init_db()
