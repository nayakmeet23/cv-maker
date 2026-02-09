"""
Projects Management API
Endpoints for projects CRUD operations
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.session import get_db
from app.models.project import Project, ProjectTag, ProjectType
from app.models.skill import Skill
from app.models.user import User
from app.core.auth import get_current_user

router = APIRouter(prefix="/api/v1", tags=["Projects"])


# Pydantic schemas
class ProjectCreate(BaseModel):
    title: str
    project_type: ProjectType
    description: str
    outcome: Optional[str] = None
    skill_ids: Optional[List[int]] = []
    tags: Optional[List[str]] = []


class APIResponse(BaseModel):
    success: bool
    data: Optional[dict | List] = None
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/projects", response_model=APIResponse)
def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a new project
    """
    # Create project
    project = Project(
        title=project_data.title,
        project_type=project_data.project_type,
        description=project_data.description,
        outcome=project_data.outcome,
        user_id=current_user.id
    )
    db.add(project)
    db.flush()
    
    # Add skill associations (only user's skills)
    if project_data.skill_ids:
        skills = db.query(Skill).filter(
            Skill.id.in_(project_data.skill_ids),
            Skill.user_id == current_user.id
        ).all()
        project.skills.extend(skills)
    
    # Add tags
    for tag_name in project_data.tags:
        tag = ProjectTag(project_id=project.id, tag=tag_name)
        db.add(tag)
    
    db.commit()
    db.refresh(project)
    
    return APIResponse(
        success=True,
        data={
            "id": project.id,
            "title": project.title,
            "project_type": project.project_type.value,
            "description": project.description,
            "outcome": project.outcome,
            "is_active": project.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in project.skills],
            "tags": [tag.tag for tag in project.tags]
        },
        message="Project created successfully"
    )


@router.get("/projects", response_model=APIResponse)
def list_projects(
    active: Optional[bool] = None,
    project_type: Optional[ProjectType] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all projects with optional filtering
    """
    query = db.query(Project).filter(Project.user_id == current_user.id)
    
    if active is not None:
        query = query.filter(Project.is_active == (1 if active else 0))
    
    if project_type:
        query = query.filter(Project.project_type == project_type)
    
    projects = query.all()
    
    projects_data = [
        {
            "id": project.id,
            "title": project.title,
            "project_type": project.project_type.value,
            "description": project.description,
            "outcome": project.outcome,
            "is_active": project.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in project.skills],
            "tags": [tag.tag for tag in project.tags]
        }
        for project in projects
    ]
    
    return APIResponse(success=True, data=projects_data)


@router.get("/projects/{project_id}", response_model=APIResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific project
    """
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        return APIResponse(
            success=False,
            error=f"Project with ID {project_id} not found"
        )
    
    return APIResponse(
        success=True,
        data={
            "id": project.id,
            "title": project.title,
            "project_type": project.project_type.value,
            "description": project.description,
            "outcome": project.outcome,
            "is_active": project.is_active,
            "skills": [{"id": skill.id, "name": skill.name} for skill in project.skills],
            "tags": [tag.tag for tag in project.tags]
        }
    )


@router.put("/projects/{project_id}", response_model=APIResponse)
def update_project(
    project_id: int,
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update an existing project
    """
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        return APIResponse(
            success=False,
            error=f"Project with ID {project_id} not found"
        )
    
    # Update fields
    project.title = project_data.title
    project.project_type = project_data.project_type
    project.description = project_data.description
    project.outcome = project_data.outcome
    
    # Update skills
    if project_data.skill_ids:
        project.skills = db.query(Skill).filter(Skill.id.in_(project_data.skill_ids)).all()
    else:
        project.skills = []
    
    # Update tags
    db.query(ProjectTag).filter(ProjectTag.project_id == project_id).delete()
    for tag_name in (project_data.tags or []):
        tag = ProjectTag(project_id=project_id, tag=tag_name)
        db.add(tag)
    
    db.commit()
    db.refresh(project)
    
    return APIResponse(
        success=True,
        message="Project updated successfully",
        data={
            "id": project.id,
            "title": project.title,
            "project_type": project.project_type.value,
            "description": project.description,
            "outcome": project.outcome
        }
    )


@router.delete("/projects/{project_id}", response_model=APIResponse)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a project
    """
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()
    
    if not project:
        return APIResponse(
            success=False,
            error=f"Project with ID {project_id} not found"
        )
    
    db.delete(project)
    db.commit()
    
    return APIResponse(
        success=True,
        message="Project deleted successfully"
    )
