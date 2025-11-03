from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.endpoints import auth, onboarding, processing
from app.core.config import settings
from app.db.database import Base, engine
from app.models import User, Onboarding, Processing  # Import models to register them

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Social Media Management API"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables automatically on startup
@app.on_event("startup")
def create_tables():
    """Create all database tables automatically on application startup."""
    Base.metadata.create_all(bind=engine)

# Include routers
app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Authentication"])
app.include_router(onboarding.router, prefix=f"{settings.API_V1_PREFIX}/onboarding", tags=["Onboarding"])
app.include_router(processing.router, prefix=f"{settings.API_V1_PREFIX}/processing", tags=["Processing"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Social Media Management API", "version": settings.VERSION}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

