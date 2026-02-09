First, a profile module to store your reusable blocks—think skills, experiences, and certifications. Second, a job description input module that parses key terms and roles. Third, a selection module where you can pick relevant blocks (manually or via some scoring logic). Fourth, a CV generator that formats everything into a tailored, ATS-friendly resume. Phase 1 (SDLC) — Requirements Definition
Module & Data Requirements (Draft v1.0)
This section defines what the system must support, not how it’s implemented yet.

1. Master Profile Management Module
Purpose:Acts as the single source of truth for all user career data. Data is stored once and reused across unlimited CVs.
1.1 Profile Metadata
Full Name
Email
Phone Number
Location (UK format: City, Country)
LinkedIn URL (optional)
GitHub / Portfolio URL (optional)

2. CV Module Repository (Core Module)
All CV content is broken into independent, reusable modules.
2.1 Skill Module
Objective: Represent skills in a structured, filterable format.
Fields:
Skill Name (e.g., Java, Python, SQL)
Skill Category
Programming Language
Framework
Tool
Database
Soft Skill
Proficiency Level (Beginner / Intermediate / Advanced)
Tags (free-text, multi-value)
Active / Inactive flag (manual control)

2.2 Experience Module
Objective: Store professional experience in granular, selectable units.
Fields:
Organization Name
Job Title
Employment Type (Internship / Part-time / Full-time / Volunteer)
Location
Start Date – End Date
Experience Description (high-level summary)
2.2.1 Experience Bullet Sub-Module
Each bullet is individually selectable.
Fields:
Bullet Text
Associated Skills (linked to Skill Module)
Tags (e.g., backend, Java, REST, automation)
Priority Flag (optional)
Active / Inactive flag

2.3 Project Module
Objective: Capture academic or personal projects as reusable CV assets.
Fields:
Project Title
Project Type (Academic / Personal / Professional)
Description
Tech Stack (linked to Skill Module)
Tags
Outcome / Impact (optional)
Active / Inactive flag

2.4 Certification & Training Module
Objective: Manage certifications dynamically per role.
Fields:
Certification Name
Issuing Organization
Year
Related Skills (linked)
Credential URL (optional)
Active / Inactive flag

2.5 Education Module
Objective: Standardised academic representation (UK CV compatible).
Fields:
Degree
Field of Study
Institution
Location
Start Year – End Year
Grade / Classification (optional)
Relevant Coursework (optional, selectable bullets)
2.6 Volunteering Module ✅ (New)
Purpose:Capture volunteering, NGO work, community contributions, and unpaid roles as first-class CV assets, independently selectable per role.
This avoids incorrectly mixing volunteering with paid experience while still enabling strong role alignment.
Functional Characteristics
Treated as a separate CV section
Fully modular and selectable
Can be included or excluded per CV instance
ATS-safe and UK CV compliant
Fields
Organization Name
Role / Position Title
Volunteering Type
NGO
Community
Academic
Open-source
Location (optional)
Start Date – End Date
Description / Summary (short)
Volunteering Bullet Sub-Module (selectable)
Volunteering Bullet Fields
Bullet Text
Associated Skills (linked to Skill Module)
Tags (e.g., education, backend, outreach, automation)
Active / Inactive flag
3. Role / CV Assembly Module
Purpose: Enables manual, role-based CV creation without rewriting content.
Functional Requirements:
Create a new CV instance
Select:
Skills
Experience bullets
Projects
Certifications
Reorder sections manually
Save CV as a named version(e.g., “Java Developer – UK – Feb 2026”)
4. ATS & UK CV Rules Engine
Purpose: Ensure output compliance.
Rules:
UK CV format (no photo, no DOB, no gender)
ATS-safe layout
Section order configurable
One-page or two-page constraint
No graphics, icons, or tables (MVP)
5. CV Export Module
Purpose: Generate final artefacts.
Supported Outputs:
PDF (primary)
DOCX (editable)
Export Controls:
Filename auto-generated
Timestamped versions
Regenerable from saved configuration
6. System Configuration Module
Purpose: Non-content settings.
Fields:
Default CV template
Default section order
Export preferences
Language (English – UK)
7. Containerisation & Deployment (Non-Functional Requirement)
Entire system must be Docker-based
Single command startup (docker compose up)
No manual dependency setup
Environment consistency guaranteed

Explicitly Out of Scope (for MVP)
Multi-user authentication
Cloud hosting
AI-generated content rewriting
Recruiter-facing features
Payments or subscriptions




Phase 2:

2. Logical Architecture (Component Breakdown)
2.1 Presentation Layer (UI)
Responsibilities
Data entry for all profile modules
Manual selection of CV modules
CV version management
Export trigger (PDF / DOCX)
Design stance
Thin UI
No business logic
Pure orchestration + validation

2.2 Application Layer (Core Business Logic)
This is the brain of the system.
a. Profile Manager
CRUD operations for:
Skills
Experience + bullets
Projects
Certifications
Education
Volunteering
Enforces schema consistency
Controls Active / Inactive flags
b. Job Description Processor
Accepts raw JD text
Extracts:
Keywords
Role signals
Skill frequency
Outputs a JD Keyword Map
Important:JD processing assists selection but never overrides manual choice.
c. CV Assembly Engine
Accepts:
Selected modules
Section order
CV rules (UK + ATS)
Produces a CV Structure Object
Guarantees:
Deterministic output
Reproducibility
d. Rules & Compliance Engine
Enforces:
UK CV standards
ATS-safe formatting
Page constraints
Acts as a gatekeeper, not a formatter
2.3 Export Layer
Responsibilities
Convert CV Structure → PDF
Convert CV Structure → DOCX
Maintain formatting parity across formats
Versioned file output
2.4 Data Persistence Layer
Initial design
Structured storage (JSON / SQLite)
Data characteristics
Human-readable
Versionable
Easy to migrate later (PostgreSQL if needed)

3 Tech stack
2. Backend Layer (Application + Business Logic)
✅ Language
Python 3.12
✅ Framework
FastAPI
Responsibilities
Acts as the single source of truth
Validates all inputs
Handles:
Profile modules
CV assembly logic
ATS & UK compliance rules
Export orchestration

3. API Layer (Frontend ↔ Backend)
✅ API Type
RESTful APIs (JSON)
Interaction model
Frontend = client
Backend = authority
Example flow:
User selects modules (HTML/JS)
JS sends JSON → FastAPI
Backend validates + assembles CV
Backend returns:
Success
Or generated file

4. Data Storage Layer
✅ Database
SQLite
✅ ORM
SQLAlchemy
Why this works
Lightweight
Structured
Docker-friendly
Perfect for single-user MVP
Easy future migration to PostgreSQL
Stored Data
Skills
Experience + bullets
Projects
Certifications
Education
Volunteering
CV versions & metadata

5. Document Generation Layer
✅ PDF
ReportLab
ATS-safe
Deterministic output
Layout control
✅ DOCX
python-docx
Editable
Recruiter-compatible
Stable formatting

6. Rendering Strategy (SEO-friendly)
Server-side rendering
FastAPI + Jinja2 templates
HTML generated on server
JS enhances interaction (not required to view content)
This gives you:
SEO compatibility
Fast first paint
Simple deployment
4. Docker-First System Design
Container Strategy
Single application container (MVP)
Explicit separation of:
App
Data
No hidden dependencies
Startup contract

docker compose up --build
No local installs. No “it works on my machine”.
5. Data Flow (End-to-End)
User enters master profile data
Data stored as modular entities
User creates CV instance
User selects modules (manual + optional JD assist)
CV Assembly Engine composes structure
Rules Engine validates compliance
Export Layer generates PDF / DOCX
CV version stored & downloadable
6. Non-Functional Design Considerations
Deterministic output (same input = same CV)
Explainable behavior (no black box)
Offline-capable (local Docker)
Extensible for:
AI rewriting (future)
Multi-user auth (future)
Cloud deploy (future)
SDLC Phase 3A — Detailed Data Models
Objective: Define authoritative schemas for every moduleOutcome: A stable data contract that unblocks APIs, UI, and persistenceRule: This phase is design-only — no endpoints, no Docker yet

Design principles (governing decisions)
Single source of truth via relational storage
Highly modular (every bullet is selectable)
ATS-safe by design (no presentation data mixed in)
Future-proof (easy migration to Postgres)
Manual-first control (Active/Inactive everywhere)

1. Profile (User Metadata)
Table: profile

id (PK)
full_name
email
phone
location
linkedin_url (nullable)
portfolio_url (nullable)
created_at
updated_at
Notes
Single-row table (single-user system)
No auth fields by design (MVP scope)

2. Skill Module
Table: skills

id (PK)
name
category
proficiency_level
is_active
created_at
updated_at
Table: skill_tags

id (PK)
skill_id (FK → skills.id)
tag
Category enum
programming_language
framework
tool
database
soft_skill

3. Experience Module
Table: experience

id (PK)
organization
job_title
employment_type
location
start_date
end_date (nullable)
summary
is_active
created_at
updated_at
Table: experience_bullets

id (PK)
experience_id (FK → experience.id)
bullet_text
priority (nullable)
is_active
Table: experience_bullet_skills

bullet_id (FK → experience_bullets.id)
skill_id (FK → skills.id)
Table: experience_bullet_tags

id (PK)
bullet_id (FK → experience_bullets.id)
tag

4. Project Module
Table: projects

id (PK)
title
project_type
description
outcome (nullable)
is_active
created_at
updated_at
Table: project_skills

project_id (FK → projects.id)
skill_id (FK → skills.id)
Table: project_tags

id (PK)
project_id (FK → projects.id)
tag

5. Certification & Training Module
Table: certifications

id (PK)
name
issuer
year
credential_url (nullable)
is_active
created_at
updated_at
Table: certification_skills

certification_id (FK → certifications.id)
skill_id (FK → skills.id)

6. Education Module
Table: education

id (PK)
degree
field_of_study
institution
location
start_year
end_year
grade (nullable)
created_at
updated_at
Table: education_courses

id (PK)
education_id (FK → education.id)
course_name
is_active

7. Volunteering Module (Approved Extension)
Table: volunteering

id (PK)
organization
role_title
volunteering_type
location (nullable)
start_date
end_date (nullable)
summary
is_active
created_at
updated_at
Table: volunteering_bullets

id (PK)
volunteering_id (FK → volunteering.id)
bullet_text
is_active
Table: volunteering_bullet_skills

bullet_id (FK → volunteering_bullets.id)
skill_id (FK → skills.id)
Table: volunteering_bullet_tags

id (PK)
bullet_id (FK → volunteering_bullets.id)
tag

8. CV Assembly (Instance-Based)
Table: cv_instances

id (PK)
name
created_at
updated_at
Table: cv_sections

id (PK)
cv_id (FK → cv_instances.id)
section_type
display_order
Table: cv_section_items

id (PK)
cv_section_id (FK → cv_sections.id)
item_type
item_id
item_type examples
skill
experience_bullet
project
certification
education
volunteering_bullet

9. Export & Versioning
Table: cv_exports

id (PK)
cv_id (FK → cv_instances.id)
format
file_path
created_at


Phase 3B — API Design
Style: REST, JSONBackend: FastAPIScope: Single-user, Docker-based MVPPrinciple: Frontend orchestrates, backend governs

Global API Standards
Base URL

/api/v1
Common Response Envelope

{
  "success": true,
  "data": {},
  "message": "optional"
}
Error Response

{
  "success": false,
  "error": "Validation error message"
}

1. Profile Management APIs
Get Profile

GET /profile
Response

{
  "full_name": "Meet Nayak",
  "email": "meet@example.com",
  "phone": "+44...",
  "location": "Leicester, UK",
  "linkedin_url": "...",
  "portfolio_url": "..."
}

Create / Update Profile

PUT /profile
Request

{
  "full_name": "Meet Nayak",
  "email": "meet@example.com",
  "phone": "+44...",
  "location": "Leicester, UK"
}

2. Skill Module APIs
Create Skill

POST /skills

{
  "name": "Java",
  "category": "programming_language",
  "proficiency_level": "Intermediate",
  "tags": ["backend", "oop"]
}

List Skills

GET /skills?active=true

Update Skill

PUT /skills/{skill_id}

Activate / Deactivate Skill

PATCH /skills/{skill_id}/status

{ "is_active": false }

3. Experience Module APIs
Create Experience

POST /experience

{
  "organization": "Top Troon Foundation",
  "job_title": "Intern",
  "employment_type": "Internship",
  "location": "UK",
  "start_date": "2024-01-01",
  "summary": "Backend development internship"
}

Add Experience Bullet

POST /experience/{experience_id}/bullets

{
  "bullet_text": "Developed REST APIs using Python",
  "skill_ids": [1, 3],
  "tags": ["backend", "api"]
}

List Experience (with bullets)

GET /experience

4. Project Module APIs
Create Project

POST /projects

{
  "title": "Hospital Management System",
  "project_type": "Academic",
  "description": "Built backend system",
  "skill_ids": [2, 4],
  "tags": ["django", "sql"]
}

List Projects

GET /projects?active=true

5. Certification Module APIs
Create Certification

POST /certifications

{
  "name": "WebSec Certificate",
  "issuer": "XYZ",
  "year": 2024,
  "skill_ids": [5]
}

List Certifications

GET /certifications

6. Education Module APIs
Create Education

POST /education

{
  "degree": "Integrated MSc",
  "field_of_study": "IT",
  "institution": "University of Leicester",
  "start_year": 2021,
  "end_year": 2025
}

List Education

GET /education

7. Volunteering Module APIs
Create Volunteering Entry

POST /volunteering

{
  "organization": "NGO ABC",
  "role_title": "Volunteer Developer",
  "volunteering_type": "NGO",
  "summary": "Built internal tools"
}

Add Volunteering Bullet

POST /volunteering/{volunteering_id}/bullets

8. Job Description Processing API (Assistive)
Submit JD

POST /job-descriptions/analyse

{
  "text": "Looking for a Java Developer with Spring and SQL"
}
Response

{
  "keywords": {
    "java": 3,
    "spring": 2,
    "sql": 1
  }
}
⚠️ Output is recommendation-only.

9. CV Assembly APIs (Critical)
Create CV Instance

POST /cv

{
  "name": "Java Developer – UK – Feb 2026"
}

Add Section to CV

POST /cv/{cv_id}/sections

{
  "section_type": "experience",
  "display_order": 2
}

Add Items to Section

POST /cv/sections/{section_id}/items

{
  "item_type": "experience_bullet",
  "item_id": 12
}

Get CV Configuration

GET /cv/{cv_id}

10. CV Export APIs
Export PDF

POST /cv/{cv_id}/export/pdf
Response

{
  "file_path": "/exports/java_dev_feb_2026.pdf"
}

Export DOCX

POST /cv/{cv_id}/export/docx

API Design Validation (Why this works)
Stateless
Predictable
Frontend-agnostic
No duplication of content
Perfectly matches your modular requirement
Easy to explain in interviews
This is clean internal-tool architecture, not overengineered SaaS fluff.

SDLC Phase 3C — Docker & Project Folder Structure
Objectives
Enforce environment consistency
Enable one-command startup
Keep architecture clean, readable, interview-ready
Support HTML/CSS/JS frontend + FastAPI backend in one system

1. High-Level Container Strategy
MVP Decision
✅ Single Docker container (monolithic app)
Why
Single-user system
Faster iteration
Less operational overhead
Clean SDLC progression
We can split frontend/backend later if needed.

2. Runtime Architecture (Inside Docker)

Browser
   ↓
HTML / CSS / JS
   ↓
FastAPI (Python)
   ↓
Business Logic
   ↓
SQLite Database
   ↓
PDF / DOCX Export
No reverse proxy needed for MVP.

3. Final Project Folder Structure (Authoritative)

cv-tailor/
│
├── app/
│   ├── main.py                # FastAPI entry point
│   │
│   ├── api/                   # API layer (Phase 3B)
│   │   ├── profile.py
│   │   ├── skills.py
│   │   ├── experience.py
│   │   ├── projects.py
│   │   ├── certifications.py
│   │   ├── education.py
│   │   ├── volunteering.py
│   │   ├── cv.py
│   │   └── job_description.py
│   │
│   ├── models/                # SQLAlchemy models (Phase 3A)
│   │   ├── base.py
│   │   ├── profile.py
│   │   ├── skill.py
│   │   ├── experience.py
│   │   ├── project.py
│   │   ├── certification.py
│   │   ├── education.py
│   │   ├── volunteering.py
│   │   └── cv.py
│   │
│   ├── services/              # Business logic
│   │   ├── cv_assembler.py
│   │   ├── rules_engine.py
│   │   ├── jd_parser.py
│   │   └── exporter.py
│   │
│   ├── db/
│   │   ├── session.py         # DB connection
│   │   └── init_db.py
│   │
│   ├── templates/             # Server-rendered HTML (SEO)
│   │   ├── base.html
│   │   ├── profile.html
│   │   ├── skills.html
│   │   ├── cv_builder.html
│   │   └── preview.html
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── main.css
│   │   ├── js/
│   │   │   └── main.js
│   │   └── assets/
│   │
│   └── exports/               # Generated PDFs & DOCX
│
├── docker/
│   └── Dockerfile
│
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
This structure:
Separates concerns cleanly
Matches SDLC phases
Is easy to explain in interviews
Scales without refactor pain
4. Dockerfile (Design-Level)

FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
Key points
Slim image
Predictable runtime
No dev-only dependencies

5. docker-compose.yml (Design-Level)

version: "3.9"

services:
  cv-tailor:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - ./app/exports:/app/app/exports
      - ./data:/app/data
    env_file:
      - .env
Why volumes matter
Persist generated CVs
Persist SQLite DB
No data loss on container rebuild

6. Environment Configuration
.env

APP_ENV=development
DATABASE_URL=sqlite:///data/cv_tailor.db
No secrets needed for MVP.

7. Startup Contract (Non-Negotiable)

docker compose up --build
That’s it.No Python install.No virtualenv.No OS issues.



