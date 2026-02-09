# Product Requirements Document (PRD)
## Modular CV Tailoring Platform (Docker-based)

---

## 1. Overview

### 1.1 Product Name
Modular CV Tailoring Platform

### 1.2 Purpose
The purpose of this system is to eliminate the need to rewrite resumes from scratch for every job application by enabling users to store career information once and generate multiple tailored, ATS-friendly CVs by selecting relevant content modules.

### 1.3 Target User
- Single user (personal use)
- Job seekers applying to multiple roles across domains
- Users requiring UK-format, ATS-compatible CVs

---

## 2. Problem Statement

Currently, tailoring a CV for each job role requires rewriting large portions of the resume, manually adding or removing experience, certifications, and skills relevant to a specific role. This process is time-consuming, error-prone, and inefficient.

---

## 3. Goals & Objectives

- Store all career data once
- Enable modular selection of CV content
- Generate role-specific CVs without rewriting
- Ensure ATS-safe and UK-compliant output
- Support PDF and DOCX export formats
- Run the entire system in a Docker-based environment

---

## 4. In-Scope Features

---

## 5. Functional Requirements

### 5.1 Master Profile Management Module

**Purpose:**  
Acts as the single source of truth for all user career data. Data is stored once and reused across unlimited CVs.

#### 5.1.1 Profile Metadata
- Full Name
- Email
- Phone Number
- Location (UK format: City, Country)
- LinkedIn URL (optional)
- GitHub / Portfolio URL (optional)

---

### 5.2 CV Module Repository (Core Module)

All CV content is broken into independent, reusable modules.

---

### 5.2.1 Skill Module

**Objective:** Represent skills in a structured, filterable format.

**Fields:**
- Skill Name (e.g., Java, Python, SQL)
- Skill Category
  - Programming Language
  - Framework
  - Tool
  - Database
  - Soft Skill
- Proficiency Level (Beginner / Intermediate / Advanced)
- Tags (free-text, multi-value)
- Active / Inactive flag (manual control)

---

### 5.2.2 Experience Module

**Objective:** Store professional experience in granular, selectable units.

**Fields:**
- Organization Name
- Job Title
- Employment Type (Internship / Part-time / Full-time / Volunteer)
- Location
- Start Date – End Date
- Experience Description (high-level summary)

#### 5.2.2.1 Experience Bullet Sub-Module

Each bullet is individually selectable.

**Fields:**
- Bullet Text
- Associated Skills (linked to Skill Module)
- Tags (e.g., backend, Java, REST, automation)
- Priority Flag (optional)
- Active / Inactive flag

---

### 5.2.3 Project Module

**Objective:** Capture academic or personal projects as reusable CV assets.

**Fields:**
- Project Title
- Project Type (Academic / Personal / Professional)
- Description
- Tech Stack (linked to Skill Module)
- Tags
- Outcome / Impact (optional)
- Active / Inactive flag

---

### 5.2.4 Certification & Training Module

**Objective:** Manage certifications dynamically per role.

**Fields:**
- Certification Name
- Issuing Organization
- Year
- Related Skills (linked)
- Credential URL (optional)
- Active / Inactive flag

---

### 5.2.5 Education Module

**Objective:** Standardised academic representation (UK CV compatible).

**Fields:**
- Degree
- Field of Study
- Institution
- Location
- Start Year – End Year
- Grade / Classification (optional)
- Relevant Coursework (optional, selectable bullets)

---

### 5.2.6 Volunteering Module

**Purpose:**  
Capture volunteering, NGO work, community contributions, and unpaid roles as first-class CV assets, independently selectable per role.

**Functional Characteristics:**
- Treated as a separate CV section
- Fully modular and selectable
- Can be included or excluded per CV instance
- ATS-safe and UK CV compliant

**Fields:**
- Organization Name
- Role / Position Title
- Volunteering Type
  - NGO
  - Community
  - Academic
  - Open-source
- Location (optional)
- Start Date – End Date
- Description / Summary (short)

#### 5.2.6.1 Volunteering Bullet Sub-Module

**Fields:**
- Bullet Text
- Associated Skills (linked to Skill Module)
- Tags (e.g., education, backend, outreach, automation)
- Active / Inactive flag

---

## 6. Role / CV Assembly Module

**Purpose:** Enables manual, role-based CV creation without rewriting content.

**Functional Requirements:**
- Create a new CV instance
- Select:
  - Skills
  - Experience bullets
  - Projects
  - Certifications
- Reorder sections manually
- Save CV as a named version  
  (e.g., “Java Developer – UK – Feb 2026”)

---

## 7. ATS & UK CV Rules Engine

**Purpose:** Ensure output compliance.

**Rules:**
- UK CV format (no photo, no DOB, no gender)
- ATS-safe layout
- Section order configurable
- One-page or two-page constraint
- No graphics, icons, or tables (MVP)

---

## 8. CV Export Module

**Purpose:** Generate final artefacts.

**Supported Outputs:**
- PDF (primary)
- DOCX (editable)

**Export Controls:**
- Filename auto-generated
- Timestamped versions
- Regenerable from saved configuration

---

## 9. System Configuration Module

**Purpose:** Non-content settings.

**Fields:**
- Default CV template
- Default section order
- Export preferences
- Language (English – UK)

---

## 10. Non-Functional Requirements

### 10.1 Containerisation & Deployment
- Entire system must be Docker-based
- Single command startup (`docker compose up`)
- No manual dependency setup
- Environment consistency guaranteed

---

## 11. Explicitly Out of Scope (MVP)

- Multi-user authentication
- Cloud hosting
- AI-generated content rewriting
- Recruiter-facing features
- Payments or subscriptions

---

## 12. Success Criteria

- User can store career data once
- User can generate multiple tailored CVs
- No manual rewriting required
- PDF and DOCX outputs are ATS-safe
- System runs fully inside Docker

---
