"""
Education Management API
Endpoints for education CRUD operations and coursework management
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.session import get_db
from app.models.education import Education, EducationCourse
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Education"])


# Pydantic schemas
class EducationCreate(BaseModel):
    degree: str
    field_of_study: str
    institution: str
    location: str
    start_year: int
    end_year: int
    grade: Optional[str] = None


class EducationCourseCreate(BaseModel):
    course_name: str


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/education", response_model=APIResponse)
def create_education(
    edu_data: EducationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new education entry
    """
    education = Education(**edu_data.dict(), user_id=current_user.id)
    db.add(education)
    db.commit()
    db.refresh(education)
    
    return APIResponse(
        success=True,
        data={
            "id": education.id,
            "degree": education.degree,
            "field_of_study": education.field_of_study,
            "institution": education.institution,
            "location": education.location,
            "start_year": education.start_year,
            "end_year": education.end_year,
            "grade": education.grade
        },
        message="Education created successfully"
    )


@router.get("/education", response_model=APIResponse)
def list_education(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all education entries with courses
    """
    educations = db.query(Education).filter(Education.user_id == current_user.id).all()
    
    edu_data = []
    for edu in educations:
        courses_data = [
            {
                "id": course.id,
                "course_name": course.course_name,
                "is_active": course.is_active
            }
            for course in edu.courses
        ]
        
        edu_data.append({
            "id": edu.id,
            "degree": edu.degree,
            "field_of_study": edu.field_of_study,
            "institution": edu.institution,
            "location": edu.location,
            "start_year": edu.start_year,
            "end_year": edu.end_year,
            "grade": edu.grade,
            "courses": courses_data
        })
    
    return APIResponse(success=True, data=edu_data)


@router.get("/education/{education_id}", response_model=APIResponse)
def get_education(
    education_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific education entry with courses
    """
    edu = db.query(Education).filter(
        Education.id == education_id,
        Education.user_id == current_user.id
    ).first()
    
    if not edu:
        return APIResponse(
            success=False,
            error=f"Education with ID {education_id} not found"
        )
    
    courses_data = [
        {
            "id": course.id,
            "course_name": course.course_name,
            "is_active": course.is_active
        }
        for course in edu.courses
    ]
    
    return APIResponse(
        success=True,
        data={
            "id": edu.id,
            "degree": edu.degree,
            "field_of_study": edu.field_of_study,
            "institution": edu.institution,
            "location": edu.location,
            "start_year": edu.start_year,
            "end_year": edu.end_year,
            "grade": edu.grade,
            "courses": courses_data
        }
    )


@router.put("/education/{education_id}", response_model=APIResponse)
def update_education(
    education_id: int,
    edu_data: EducationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update an education entry
    """
    edu = db.query(Education).filter(
        Education.id == education_id,
        Education.user_id == current_user.id
    ).first()
    
    if not edu:
        return APIResponse(
            success=False,
            error=f"Education with ID {education_id} not found"
        )
    
    # Update fields
    for key, value in edu_data.dict().items():
        setattr(edu, key, value)
    
    db.commit()
    db.refresh(edu)
    
    # Return updated data with courses
    courses_data = [
        {
            "id": course.id,
            "course_name": course.course_name,
            "is_active": course.is_active
        }
        for course in edu.courses
    ]
    
    return APIResponse(
        success=True,
        data={
            "id": edu.id,
            "degree": edu.degree,
            "field_of_study": edu.field_of_study,
            "institution": edu.institution,
            "location": edu.location,
            "start_year": edu.start_year,
            "end_year": edu.end_year,
            "grade": edu.grade,
            "courses": courses_data
        },
        message="Education updated successfully"
    )


@router.post("/education/{education_id}/courses", response_model=APIResponse)
def add_education_course(
    education_id: int,
    course_data: EducationCourseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Add a course to an education entry
    """
    # Check if education exists and belongs to user
    edu = db.query(Education).filter(
        Education.id == education_id,
        Education.user_id == current_user.id
    ).first()
    if not edu:
        return APIResponse(
            success=False,
            error=f"Education with ID {education_id} not found"
        )
    
    # Create course
    course = EducationCourse(
        education_id=education_id,
        course_name=course_data.course_name
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    
    return APIResponse(
        success=True,
        data={
            "id": course.id,
            "course_name": course.course_name,
            "is_active": course.is_active
        },
        message="Course added successfully"
    )


@router.delete("/education/{education_id}", response_model=APIResponse)
def delete_education(
    education_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete an education entry (cascades to courses)
    """
    edu = db.query(Education).filter(
        Education.id == education_id,
        Education.user_id == current_user.id
    ).first()
    
    if not edu:
        return APIResponse(
            success=False,
            error=f"Education with ID {education_id} not found"
        )
    
    db.delete(edu)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Education deleted successfully"
    )
