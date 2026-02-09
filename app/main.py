"""
CV Maker Platform - Main Application Entry Point
FastAPI application with server-side rendering using Jinja2 templates
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import os

# Import database initialization
from app.db.session import engine
from app.db.base import Base

# Import all models to ensure they're registered with SQLAlchemy
from app.models import (
    Profile, Skill, SkillTag, Experience, ExperienceBullet,
    Project, Certification, Education, Volunteering,
    CVInstance, CVSection, CVSectionItem, CVExport
)

# Create FastAPI application
app = FastAPI(
    title="CV Maker Platform",
    description="Modular CV Tailoring Platform - Store career data once, generate multiple tailored CVs",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Set up static files
static_path = Path(__file__).parent / "static"
static_path.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Set up templates
templates_path = Path(__file__).parent / "templates"
templates_path.mkdir(exist_ok=True)
templates = Jinja2Templates(directory=str(templates_path))

# Create database tables
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")
    print(f"📊 Database location: {os.getenv('DATABASE_URL', 'sqlite:///data/cv_tailor.db')}")

# Root endpoint - Landing page
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """
    Landing page
    """
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    """
    Profile management page
    """
    return templates.TemplateResponse("profile.html", {"request": request})


@app.get("/skills", response_class=HTMLResponse)
async def skills_page(request: Request):
    """
    Skills management page
    """
    return templates.TemplateResponse("skills.html", {"request": request})


@app.get("/experience", response_class=HTMLResponse)
async def experience_page(request: Request):
    """
    Experience management page
    """
    return templates.TemplateResponse("experience.html", {"request": request})


@app.get("/projects", response_class=HTMLResponse)
async def projects_page(request: Request):
    """
    Projects management page
    """
    return templates.TemplateResponse("projects.html", {"request": request})


@app.get("/certifications", response_class=HTMLResponse)
async def certifications_page(request: Request):
    """
    Certifications management page
    """
    return templates.TemplateResponse("certifications.html", {"request": request})


@app.get("/education", response_class=HTMLResponse)
async def education_page(request: Request):
    """
    Education management page
    """
    return templates.TemplateResponse("education.html", {"request": request})


@app.get("/volunteering", response_class=HTMLResponse)
async def volunteering_page(request: Request):
    """
    Volunteering management page
    """
    return templates.TemplateResponse("volunteering.html", {"request": request})


# Authentication pages
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """
    User login page
    """
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    """
    User signup/registration page
    """
    return templates.TemplateResponse("signup.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    """
    User dashboard page (protected by client-side auth)
    """
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/cv-builder", response_class=HTMLResponse)
async def cv_builder_page(request: Request):
    """
    CV Builder Interface
    """
    return templates.TemplateResponse("cv_builder.html", {"request": request})


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "CV Maker Platform",
        "version": "1.0.0"
    }


# API Router imports will be added here as we build them
# Example:
# from app.api import profile, skills, experience, projects, certifications, education, volunteering, cv
# from app.api import profile, skills, experience, projects, certifications, education, volunteering, cv
from app.api import profile, skills, experience, projects, certifications, education, volunteering, cv, auth, cv_builder, dashboard

# Register API routers
app.include_router(auth.router)  # Auth must be first
app.include_router(dashboard.router)
app.include_router(profile.router)
app.include_router(skills.router)
app.include_router(experience.router)
app.include_router(projects.router)
app.include_router(certifications.router)
app.include_router(education.router)
app.include_router(volunteering.router)
app.include_router(cv.router)
app.include_router(cv_builder.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=True
    )
