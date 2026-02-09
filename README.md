# CV Maker Platform 🎯

> **Modular CV Tailoring Platform** - Store career data once, generate unlimited tailored, ATS-friendly CVs

A Docker-based application that eliminates the need to rewrite resumes from scratch for every job application. Build your career profile once, then select relevant modules to generate role-specific CVs in seconds.

![Status](https://img.shields.io/badge/status-active-success)
![Docker](https://img.shields.io/badge/docker-ready-blue)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green)

---

## ✨ Features

- 🎯 **Modular Content Management** - Break career data into reusable blocks (skills, experiences, projects, certifications)
- 🇬🇧 **UK CV Compliant** - Automatically formatted to UK standards (no photos, DOB, or personal data)
- 🤖 **ATS-Optimized** - Clean, machine-readable format that passes ATS scanners
- 📄 **Multi-Format Export** - Generate both PDF (submissions) and DOCX (editable) formats
- 💾 **Store Once, Use Forever** - Enter data once, reuse across unlimited CVs
- 🐳 **Docker-First** - One command setup, consistent environment guaranteed

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- No local Python installation required!

### Installation

```bash
# Clone or navigate to the project directory
cd cv-maker

# Start the application
docker compose up --build
```

That's it! The application will be available at:
- **Frontend**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs

### First Time Setup

1. Navigate to http://localhost:8000
2. Click "Setup Profile" to add your contact information
3. Add your skills, experiences, projects, certifications
4. Click "Build CV" to create your first tailored CV
5. Export as PDF or DOCX

---

## 📁 Project Structure

```
cv-maker/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── api/                 # REST API endpoints
│   ├── models/              # SQLAlchemy database models
│   ├── services/            # Business logic (CV assembly, export)
│   ├── db/                  # Database configuration
│   ├── templates/           # Server-rendered HTML pages
│   └── static/              # CSS, JavaScript, assets
├── docker/
│   └── Dockerfile           # Application container definition
├── docker-compose.yml       # Service orchestration
├── requirements.txt         # Python dependencies
└── .env                     # Environment configuration
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | FastAPI (Python 3.12) |
| **Database** | SQLite + SQLAlchemy ORM |
| **Frontend** | HTML5 + CSS3 + Vanilla JS |
| **Templates** | Jinja2 (server-side rendering) |
| **PDF Export** | ReportLab |
| **DOCX Export** | python-docx |
| **Deployment** | Docker + Docker Compose |

---

## 📊 Architecture Overview

```
Browser
   ↓
HTML/CSS/JS (Server-Rendered)
   ↓
FastAPI REST API
   ↓
Business Logic Layer
 ├─ CV Assembly Engine
 ├─ Rules Engine (ATS + UK Format)
 └─ Export Service (PDF/DOCX)
   ↓
SQLite Database
```

---

## 🎨 Key Modules

### Profile Management
Store contact information: name, email, phone, location, LinkedIn, portfolio links

### Module Repository
- **Skills** - Categorized with proficiency levels, tags, active/inactive flags
- **Experience** - Jobs with individually selectable bullet points
- **Projects** - Academic/personal/professional with tech stacks
- **Certifications** - Training credentials with related skills
- **Education** - Academic background with optional coursework
- **Volunteering** - NGO/community work as first-class CV assets

### CV Assembly
- Create named CV instances (e.g., "Java Developer - UK - Feb 2026")
- Select relevant modules per role
- Reorder sections manually
- Save configurations for reproducibility

### Export Engine
- **PDF** - ATS-safe, print-ready format
- **DOCX** - Editable format for quick modifications
- Timestamped file naming
- Regenerate from saved configurations

---

## 📖 Usage

### Building Your First CV

1. **Setup Profile**
   ```
   Navigate to: /profile
   Fill in: Name, Email, Phone, Location, LinkedIn, GitHub
   ```

2. **Add Content Modules**
   ```
   /skills        → Add technical & soft skills
   /experience    → Add work history with bullets
   /projects      → Add academic/personal projects
   /certifications → Add training & certs
   /education     → Add academic background
   /volunteering  → Add community work
   ```

3. **Assemble CV**
   ```
   Navigate to: /cv-builder
   Select: Relevant modules for the target role
   Reorder: Sections as needed
   Name: "Backend Developer - FinTech - Feb 2026"
   ```

4. **Export**
   ```
   Choose format: PDF or DOCX
   Download and apply!
   ```

---

## 🐳 Docker Commands

```bash
# Start application (detached mode)
docker compose up -d

# View logs
docker compose logs -f

# Stop application
docker compose down

# Rebuild after code changes
docker compose up --build

# Access container shell
docker compose exec cv-tailor bash
```

---

## 🔒 Data Persistence

All data is persisted through Docker volumes:
- **Database**: `./data/cv_tailor.db` (SQLite)
- **Exports**: `./app/exports/` (Generated PDFs/DOCX)

Data survives container restarts and rebuilds.

---

## 🚧 Development Workflow

### Phase-Based Implementation
The project follows an incremental SDLC approach:
1. ✅ **Phase 1**: Foundation & Docker Setup
2. 🔄 **Phase 2**: Database Models (In Progress)
3. ⏳ **Phase 3**: API Endpoints
4. ⏳ **Phase 4**: Business Logic
5. ⏳ **Phase 5**: Frontend UI
6. ⏳ **Phase 6**: Integration & Testing
7. ⏳ **Phase 7**: Documentation & Polish

---

## 🎯 Design Principles

- **Single Source of Truth** - Career data stored once, reused infinitely
- **Modular by Design** - Every component is independently selectable
- **ATS-Safe First** - No graphics, icons, or tables (MVP)
- **UK CV Standards** - No photos, DOB, gender by default
- **Deterministic Output** - Same input always produces same CV
- **Docker-First** - Zero manual dependency setup

---

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

---

## 🤝 Contributing

This is a single-user MVP focused on personal use. Future enhancements may include:
- Multi-user authentication
- Cloud deployment
- AI-powered content rewriting
- Template customization
- Analytics dashboard

---

## 📄 License

Private project for personal use.

---

## 🙏 Acknowledgments

Built with modern web development best practices:
- Clean architecture
- RESTful API design
- Responsive UI/UX
- Docker containerization
- ATS compliance standards

---

**Made with ❤️ for job seekers tired of rewriting CVs**
