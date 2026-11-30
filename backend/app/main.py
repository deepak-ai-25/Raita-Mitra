import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.core.database import engine, Base, SessionLocal
from backend.app.db.seed_data import seed_database
from backend.app.api.v1.router import api_router
from backend.app.services.groq_service import groq_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("krishi_mitra.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize Database and Seed Authoritative Data
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)

    logger.info("Checking and seeding agricultural records...")
    db = SessionLocal()
    try:
        seed_database(db)
    except Exception as e:
        logger.error("Error during database seed: %s", str(e))
    finally:
        db.close()

    if groq_service.is_configured():
        logger.info("Groq API configured with model: %s", groq_service.model)
    else:
        logger.warning(
            "GROQ_API_KEY is not configured in backend environment. "
            "Running in rule-based RAG fallback mode. Configure GROQ_API_KEY to enable live AI reasoning."
        )

    yield
    logger.info("Shutting down Krishi Mitra backend...")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Multilingual Voice-First AI Agricultural Assistant for Indian Farmers using Groq",
    lifespan=lifespan
)

# CORS setup
origins = [
    settings.FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all during development for mobile devices on LAN
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API v1 router
app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "status": "online",
        "description": "Multilingual AI Agricultural Assistant powered by Groq",
        "api_docs": "/docs",
        "groq_configured": groq_service.is_configured(),
        "default_language": settings.DEFAULT_LANGUAGE
    }
