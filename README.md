# Construction Wearable Documentation Solution - MVP

Body-worn camera solution for NZ construction site managers that enables hands-free documentation via selective voice notes. The system automatically generates structured daily reports integrated with project management tools.

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Poetry (for local development)
- AWS Account (for S3 storage)
- OpenAI API key
- Anthropic API key

### Environment Setup

1. Copy environment file:
```bash
cp backend/.env.example backend/.env
```

2. Fill in required API keys in `backend/.env`:
- `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `AWS_S3_BUCKET`

### Running with Docker

```bash
# Start all services
cd infrastructure
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Local Development

```bash
# Backend setup
cd backend
poetry install
poetry run python scripts/seed_db.py

# Start services manually
poetry run uvicorn app.main:app --reload  # Terminal 1
poetry run celery -A app.tasks worker --loglevel=info  # Terminal 2
```

### Access

- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Project Structure

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/v1/         # API routes
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── tasks/          # Celery tasks
│   │   └── utils/          # Utilities
│   ├── scripts/            # Helper scripts
│   └── tests/              # Test suite
├── infrastructure/         # Docker configs
└── CLAUDE.md              # Development guide
```

## Key Features

- ✅ Video upload and cloud storage (AWS S3)
- ✅ Audio extraction from video (FFmpeg)
- ✅ Speech-to-text transcription (OpenAI Whisper)
- ✅ NLP observation extraction (Anthropic Claude)
- ✅ Photo extraction at observation timestamps
- ✅ Automated daily report generation (Word/PDF)
- ✅ Background task processing (Celery)
- ✅ RESTful API with OpenAPI docs

## API Endpoints

### Core Endpoints
- `POST /api/v1/upload` - Upload video from device
- `GET /api/v1/observations` - List observations
- `GET /api/v1/projects` - List projects
- `GET /api/v1/reports` - List generated reports
- `POST /api/v1/reports/generate` - Generate new report

See full API documentation at http://localhost:8000/docs

## Development

### Database Migrations

```bash
# Create migration
poetry run alembic revision --autogenerate -m "Description"

# Apply migration
poetry run alembic upgrade head

# Rollback
poetry run alembic downgrade -1
```

### Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=app tests/
```

### Linting

```bash
# Format code
poetry run black app/
poetry run ruff check app/ --fix
```

## Documentation

- **CLAUDE.md** - Comprehensive development guide with step-by-step instructions
- **API Docs** - Auto-generated OpenAPI documentation at /docs
- **Architecture** - See CLAUDE.md for detailed architecture overview

## Technology Stack

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Task Queue**: Celery + Redis
- **Storage**: AWS S3
- **AI**: OpenAI Whisper, Anthropic Claude
- **Processing**: FFmpeg, python-docx, Pillow
- **Infrastructure**: Docker, Docker Compose

## License

Proprietary - All Rights Reserved

## Support

For development questions, refer to CLAUDE.md or contact the development team.
