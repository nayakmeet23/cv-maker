"""
Quick script to check if users were created in the database
"""
import sys
sys.path.insert(0, '/app')

from app.db.session import SessionLocal
from app.models.user import User

db = SessionLocal()
users = db.query(User).all()

print(f"Total users in database: {len(users)}")
for user in users:
    print(f"  - {user.email} | {user.full_name} | Created: {user.created_at}")

db.close()
