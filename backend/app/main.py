from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.api.v1 import uploads, observations, reports, devices, projects

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API for Construction Wearable Documentation Solution"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(uploads.router, prefix="/api/v1", tags=["uploads"])
app.include_router(observations.router, prefix="/api/v1", tags=["observations"])
app.include_router(reports.router, prefix="/api/v1", tags=["reports"])
app.include_router(devices.router, prefix="/api/v1", tags=["devices"])
app.include_router(projects.router, prefix="/api/v1", tags=["projects"])


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "app": settings.APP_NAME
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "ConstructCam API",
        "docs": "/docs",
        "version": settings.APP_VERSION
    }
