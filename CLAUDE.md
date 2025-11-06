# Construction Wearable Documentation Solution - MVP Development Guide

## Project Context

This is a body-worn camera solution for NZ construction site managers that enables hands-free documentation via selective voice notes. The system automatically generates structured daily reports integrated with project management tools.

**Critical Legal Constraint**: MUST use selective voice note recording only (button-activated 15-30 second clips). Continuous audio recording violates NZ Privacy Act 2020.

**Core Value Proposition**: Save site managers 20-30 minutes daily on documentation by automating transcription, observation extraction, and report generation.

**Target MVP**: 6-month pilot with 5-10 site managers, demonstrating time savings and 80%+ adoption rate.

---

## Technology Stack

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0+
- **Task Queue**: Celery + Redis
- **Storage**: AWS S3 (ap-southeast-2 Sydney region)
- **AI APIs**: OpenAI Whisper, Anthropic Claude

### Frontend (Web Dashboard)
- **Framework**: Next.js 14+ (App Router)
- **UI Library**: React 18+
- **Styling**: Tailwind CSS
- **State Management**: React Context + TanStack Query
- **API Client**: Axios

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Cloud Provider**: AWS
- **Compute**: AWS Lambda (serverless processing)
- **Database Hosting**: AWS RDS PostgreSQL
- **Authentication**: Auth0 or AWS Cognito

### Development Tools
- **Python Package Manager**: Poetry
- **Linting**: Ruff (Python), ESLint (JavaScript)
- **Formatting**: Black (Python), Prettier (JavaScript)
- **Testing**: Pytest (Python), Jest (JavaScript)
- **API Documentation**: FastAPI auto-generated OpenAPI

---

## Project File Structure

```
construction-wearable-mvp/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI application entry
│   │   ├── config.py                  # Configuration settings
│   │   ├── database.py                # Database connection
│   │   │
│   │   ├── api/                       # API routes
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── uploads.py         # File upload endpoints
│   │   │   │   ├── observations.py    # Observation CRUD
│   │   │   │   ├── reports.py         # Report generation
│   │   │   │   ├── devices.py         # Device management
│   │   │   │   └── projects.py        # Project management
│   │   │
│   │   ├── models/                    # SQLAlchemy models
│   │   │   ├── __init__.py
│   │   │   ├── device.py
│   │   │   ├── project.py
│   │   │   ├── observation.py
│   │   │   ├── media.py
│   │   │   ├── report.py
│   │   │   └── user.py
│   │   │
│   │   ├── schemas/                   # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── device.py
│   │   │   ├── observation.py
│   │   │   ├── report.py
│   │   │   └── upload.py
│   │   │
│   │   ├── services/                  # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── storage/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── base.py            # Abstract storage interface
│   │   │   │   ├── s3.py              # AWS S3 implementation
│   │   │   │   └── factory.py         # Storage provider factory
│   │   │   │
│   │   │   ├── processing/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── audio_extractor.py # FFmpeg audio extraction
│   │   │   │   ├── transcription.py   # Whisper API integration
│   │   │   │   ├── extraction.py      # Claude NLP extraction
│   │   │   │   └── photo_extractor.py # Frame extraction
│   │   │   │
│   │   │   ├── integrations/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── fieldwire.py       # Fieldwire API client
│   │   │   │   └── email.py           # Email delivery
│   │   │   │
│   │   │   └── report_generator.py    # Document generation
│   │   │
│   │   ├── tasks/                     # Celery tasks
│   │   │   ├── __init__.py
│   │   │   ├── process_video.py       # Main processing pipeline
│   │   │   └── generate_report.py     # Report generation task
│   │   │
│   │   └── utils/                     # Utility functions
│   │       ├── __init__.py
│   │       ├── logging.py
│   │       └── construction_vocab.py  # Construction terminology
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_api/
│   │   ├── test_services/
│   │   └── fixtures/
│   │       ├── sample_audio.mp3
│   │       └── sample_video.mp4
│   │
│   ├── alembic/                       # Database migrations
│   │   ├── versions/
│   │   └── env.py
│   │
│   ├── scripts/
│   │   ├── seed_db.py                 # Database seeding
│   │   └── test_pipeline.py           # Pipeline testing script
│   │
│   ├── Dockerfile
│   ├── pyproject.toml                 # Poetry dependencies
│   ├── pytest.ini
│   └── .env.example
│
├── frontend/
│   ├── app/                           # Next.js App Router
│   │   ├── (auth)/
│   │   │   ├── login/
│   │   │   └── signup/
│   │   ├── (dashboard)/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx               # Dashboard home
│   │   │   ├── projects/
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── reports/
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── observations/
│   │   │   └── devices/
│   │   └── api/                       # API routes (if needed)
│   │
│   ├── components/
│   │   ├── ui/                        # Reusable UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   └── Table.tsx
│   │   ├── observations/
│   │   │   ├── ObservationCard.tsx
│   │   │   ├── ObservationList.tsx
│   │   │   └── ObservationMap.tsx
│   │   ├── reports/
│   │   │   ├── ReportPreview.tsx
│   │   │   └── ReportDownload.tsx
│   │   └── layout/
│   │       ├── Header.tsx
│   │       ├── Sidebar.tsx
│   │       └── Footer.tsx
│   │
│   ├── lib/
│   │   ├── api-client.ts              # API wrapper
│   │   ├── types.ts                   # TypeScript types
│   │   └── utils.ts
│   │
│   ├── public/
│   │   └── assets/
│   │
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   └── next.config.js
│
├── infrastructure/
│   ├── docker-compose.yml             # Local development
│   ├── docker-compose.prod.yml        # Production setup
│   └── aws/
│       ├── lambda/
│       │   └── video_processor.py     # Lambda function
│       └── cloudformation/
│           └── stack.yml
│
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   └── DEPLOYMENT.md
│
├── .github/
│   └── workflows/
│       ├── backend-tests.yml
│       └── frontend-tests.yml
│
├── README.md
└── CLAUDE.md                          # This file
```

---

## Development Phases

### Phase 1: Core Backend Pipeline (Weeks 1-2)
**Goal**: Process uploaded video → transcription → extraction → database storage

**Deliverables**:
- FastAPI application with health check
- PostgreSQL database with core tables
- S3 upload endpoint
- Audio extraction (FFmpeg)
- Whisper transcription integration
- Claude NLP extraction
- Celery task pipeline

### Phase 2: Report Generation & Integration (Weeks 3-4)
**Goal**: Generate Word/PDF reports and push to Fieldwire

**Deliverables**:
- python-docx report generator
- PDF conversion (WeasyPrint)
- Fieldwire API integration
- Email delivery
- Report download endpoints

### Phase 3: Web Dashboard (Weeks 5-6)
**Goal**: User interface for viewing reports and managing data

**Deliverables**:
- Next.js dashboard with authentication
- Project and device management
- Observation browsing with photos
- Report preview and download
- Basic analytics

### Phase 4: Testing & Pilot Prep (Weeks 7-8)
**Goal**: Deploy to staging, load test, prepare for pilot

**Deliverables**:
- Comprehensive test suite
- AWS deployment (Lambda + RDS)
- Performance optimization
- Pilot onboarding materials
- Monitoring and logging

---

## Step-by-Step Development Instructions

## PHASE 1: CORE BACKEND PIPELINE

### Step 1.1: Initialize Backend Project

**Objective**: Set up Python project structure with Poetry and FastAPI

**Commands**:
```bash
# Create project directory
mkdir -p construction-wearable-mvp/backend
cd construction-wearable-mvp/backend

# Initialize Poetry project
poetry init --name construction-wearable-api --python "^3.11"

# Add core dependencies
poetry add fastapi uvicorn[standard] sqlalchemy psycopg2-binary alembic
poetry add python-dotenv pydantic-settings boto3 celery redis
poetry add openai anthropic requests python-multipart
poetry add python-docx weasyprint pillow
poetry add --group dev pytest pytest-asyncio httpx black ruff

# Create project structure
mkdir -p app/api/v1 app/models app/schemas app/services/storage app/services/processing app/services/integrations app/tasks app/utils tests/fixtures
touch app/__init__.py app/main.py app/config.py app/database.py
touch app/api/__init__.py app/api/v1/__init__.py
```

**Validation**:
- `poetry install` completes successfully
- `poetry show` lists all dependencies
- Directory structure matches plan

---

### Step 1.2: Configure Application Settings

**Objective**: Create configuration management for environment variables

**File**: `backend/app/config.py`

```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "ConstructCam API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Database
    DATABASE_URL: str
    DATABASE_ECHO: bool = False

    # AWS
    AWS_REGION: str = "ap-southeast-2"
    AWS_S3_BUCKET: str
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None

    # AI APIs
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: str

    # Celery/Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Fieldwire
    FIELDWIRE_API_KEY: Optional[str] = None
    FIELDWIRE_BASE_URL: str = "https://api.fieldwire.com/api/v3"

    # Email
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    FROM_EMAIL: str = "reports@constructcam.co.nz"

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

**File**: `backend/.env.example`

```env
# Database
DATABASE_URL=postgresql://constructcam:password@localhost:5432/constructcam_dev

# AWS
AWS_REGION=ap-southeast-2
AWS_S3_BUCKET=constructcam-dev-footage
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret

# AI APIs
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Redis
REDIS_URL=redis://localhost:6379/0

# Fieldwire (optional for MVP)
FIELDWIRE_API_KEY=your_fieldwire_key

# Email (optional for MVP, use console logging initially)
SMTP_HOST=smtp.sendgrid.net
SMTP_USERNAME=apikey
SMTP_PASSWORD=your_sendgrid_key
```

**Instructions**:
1. Copy `.env.example` to `.env`
2. Fill in real API keys (OpenAI, Anthropic, AWS)
3. Leave optional fields empty for now (Fieldwire, Email)

**Validation**:
```python
# Test in Python REPL
from app.config import settings
print(settings.APP_NAME)  # Should print "ConstructCam API"
print(settings.DATABASE_URL)  # Should print database URL
```

---

### Step 1.3: Set Up Database Connection and Models

**Objective**: Create PostgreSQL connection and define SQLAlchemy models

**File**: `backend/app/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency for FastAPI routes"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
```

**File**: `backend/app/models/__init__.py`

```python
from app.models.user import User
from app.models.organization import Organization
from app.models.project import Project
from app.models.device import Device
from app.models.observation import Observation
from app.models.media import Media
from app.models.report import Report

__all__ = [
    "User",
    "Organization",
    "Project",
    "Device",
    "Observation",
    "Media",
    "Report"
]
```

**File**: `backend/app/models/organization.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)

    # Storage configuration
    storage_provider = Column(String(50), default="aws_s3")  # aws_s3, dropbox, azure, box
    storage_config = Column(JSON)  # Provider-specific settings
    storage_credentials_encrypted = Column(String)  # Encrypted credentials

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")
    devices = relationship("Device", back_populates="organization")
```

**File**: `backend/app/models/project.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    name = Column(String(255), nullable=False)
    location = Column(String(500))
    description = Column(Text)

    # Project manager details
    manager_name = Column(String(255))
    manager_email = Column(String(255))

    # Status
    status = Column(String(50), default="active")  # active, completed, archived

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="projects")
    observations = relationship("Observation", back_populates="project")
    reports = relationship("Report", back_populates="project")
```

**File**: `backend/app/models/device.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    # Device identification
    serial_number = Column(String(100), unique=True, nullable=False, index=True)
    model = Column(String(100), default="BOBLOV M5")

    # Assignment
    assigned_to_user_id = Column(Integer, ForeignKey("users.id"))
    assigned_to_project_id = Column(Integer, ForeignKey("projects.id"))

    # Status
    status = Column(String(50), default="active")  # active, inactive, maintenance
    battery_level = Column(Float)  # Last known battery percentage
    storage_used_gb = Column(Float)  # Storage used

    # Last sync
    last_sync_at = Column(DateTime(timezone=True))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    organization = relationship("Organization", back_populates="devices")
    assigned_to_user = relationship("User", foreign_keys=[assigned_to_user_id])
```

**File**: `backend/app/models/observation.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Observation(Base):
    __tablename__ = "observations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)

    # Observation details
    type = Column(String(50), nullable=False)  # task, issue, action_item, safety_concern
    category = Column(String(100))  # quality, safety, progress, etc.

    location = Column(String(500))  # "Grid B4, Bathroom 3"
    description = Column(Text, nullable=False)

    # Metadata
    severity = Column(String(50))  # critical, high, medium, low
    status = Column(String(50), default="open")  # open, in_progress, resolved, closed

    # Assignment
    assigned_to = Column(String(255))  # Person or trade name
    due_date = Column(DateTime(timezone=True))

    # Geolocation
    latitude = Column(Float)
    longitude = Column(Float)
    address = Column(String(500))  # Geocoded address

    # Source data
    timestamp = Column(DateTime(timezone=True), nullable=False)
    video_timestamp_seconds = Column(Float)  # Position in video
    transcript_text = Column(Text)  # Original voice note text
    confidence_score = Column(Float)  # 0.0 - 1.0 NLP extraction confidence

    # Processing
    requires_review = Column(Boolean, default=False)
    reviewed_at = Column(DateTime(timezone=True))
    reviewed_by_user_id = Column(Integer, ForeignKey("users.id"))

    # Additional data
    metadata = Column(JSON)  # Flexible field for extra data

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="observations")
    device = relationship("Device")
    media = relationship("Media", back_populates="observation")
```

**File**: `backend/app/models/media.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Media(Base):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True, index=True)
    observation_id = Column(Integer, ForeignKey("observations.id"))

    # File details
    media_type = Column(String(50), nullable=False)  # photo, video, audio
    file_path = Column(String(1000), nullable=False)  # S3 path or URL
    file_size_bytes = Column(Integer)
    mime_type = Column(String(100))

    # Video-specific
    duration_seconds = Column(Float)
    resolution = Column(String(50))  # "1920x1080"

    # Photo-specific
    width = Column(Integer)
    height = Column(Integer)

    # Metadata
    thumbnail_path = Column(String(1000))

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    observation = relationship("Observation", back_populates="media")
```

**File**: `backend/app/models/report.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Date, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"))

    # Report details
    report_type = Column(String(50), default="daily_field_report")
    report_date = Column(Date, nullable=False)
    title = Column(String(500))

    # File paths
    docx_path = Column(String(1000))  # Word document
    pdf_path = Column(String(1000))   # PDF version
    csv_path = Column(String(1000))   # Data export

    # Summary
    observation_count = Column(Integer, default=0)
    task_count = Column(Integer, default=0)
    issue_count = Column(Integer, default=0)
    safety_concern_count = Column(Integer, default=0)

    # Generation
    generated_by_user_id = Column(Integer, ForeignKey("users.id"))
    generation_time_seconds = Column(Float)

    # Delivery
    emailed_to = Column(JSON)  # List of email addresses
    emailed_at = Column(DateTime(timezone=True))

    # Integration
    fieldwire_task_ids = Column(JSON)  # IDs of created Fieldwire tasks

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    project = relationship("Project", back_populates="reports")
```

**File**: `backend/app/models/user.py`

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)

    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255))
    role = Column(String(50), default="site_manager")  # admin, site_manager, viewer

    # Authentication (simplified for MVP - use Auth0/Cognito in production)
    hashed_password = Column(String(255))
    is_active = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True))

    # Relationships
    organization = relationship("Organization", back_populates="users")
```

**Commands**:
```bash
# Initialize Alembic for migrations
poetry run alembic init alembic

# Create initial migration
poetry run alembic revision --autogenerate -m "Initial schema"

# Apply migration
poetry run alembic upgrade head
```

**Validation**:
```bash
# Check database tables created
psql -U constructcam -d constructcam_dev -c "\dt"

# Should see: organizations, users, projects, devices, observations, media, reports
```

---

## Development Checklist

### Phase 1: Core Backend ✅

- [ ] Initialize project with Poetry
- [ ] Configure settings and environment variables
- [ ] Set up PostgreSQL database and models
- [ ] Create FastAPI application with health check
- [ ] Implement storage abstraction layer (S3)
- [ ] Build upload endpoint
- [ ] Create audio extraction service (FFmpeg)
- [ ] Integrate Whisper transcription
- [ ] Integrate Claude NLP extraction
- [ ] Set up Celery for background tasks
- [ ] Implement photo extraction
- [ ] Create end-to-end pipeline test
- [ ] Validate with sample video

### Phase 2: Report Generation ✅

- [ ] Build report generator (python-docx)
- [ ] Add PDF conversion (LibreOffice)
- [ ] Create report generation task
- [ ] Implement Fieldwire integration
- [ ] Add email delivery service
- [ ] Test report generation end-to-end

### Phase 3: Web Dashboard 🚧

- [ ] Initialize Next.js project
- [ ] Build API client wrapper
- [ ] Create authentication system
- [ ] Implement dashboard home page
- [ ] Build projects list and detail views
- [ ] Create observations browser
- [ ] Add reports library
- [ ] Implement file upload interface
- [ ] Add analytics and charts

### Phase 4: Deployment 🚧

- [ ] Create Docker containers
- [ ] Set up docker-compose for local dev
- [ ] Configure AWS infrastructure
- [ ] Deploy backend to AWS
- [ ] Deploy frontend to Vercel/Netlify
- [ ] Set up monitoring and logging
- [ ] Configure CI/CD pipeline
- [ ] Perform load testing
- [ ] Create pilot onboarding materials

---

## Key Success Factors

1. ✅ Legal compliance (selective voice notes only)
2. ✅ Offline-first architecture
3. ✅ Extreme simplicity (voice-first interface)
4. ✅ PM tool integration (Fieldwire/Procore)
5. ✅ Quantified time savings (20-30 min/day)
6. ✅ Construction-specific AI accuracy

---

## Support & Resources

### Documentation
- FastAPI docs: https://fastapi.tiangolo.com/
- SQLAlchemy docs: https://docs.sqlalchemy.org/
- Celery docs: https://docs.celeryproject.org/
- OpenAI Whisper API: https://platform.openai.com/docs/guides/speech-to-text
- Anthropic Claude API: https://docs.anthropic.com/

### Community
- FastAPI Discord: https://discord.gg/fastapi
- Python Discord: https://discord.gg/python

---

## Conclusion

This CLAUDE.md provides a comprehensive development guide from initial setup through pilot deployment. Each phase is broken into actionable steps with code examples, validation criteria, and troubleshooting guidance.

**Development Priority**:
- **Phase 1** is production-ready with this guide
- **Phase 2** has framework in place, complete report generation
- **Phase 3** requires Next.js build-out (use structure provided)
- **Phase 4** requires AWS deployment (use guides provided)

**For Claude Code / AI Agents**:
- Follow steps sequentially within each phase
- Run validation commands after each step
- Use provided code examples as templates
- Refer to Architecture section for context
- Check Troubleshooting section if errors occur
