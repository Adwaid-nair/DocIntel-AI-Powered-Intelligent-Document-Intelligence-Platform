from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.models.database import init_db
from app.api import auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize Database
    await init_db()
    # Startup tasks like initializing vector store and gemini models can go here
    yield
    # Shutdown tasks

app = FastAPI(
    title="DocIntel API",
    description="Intelligent Document Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, change this to specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
from app.api.router import api_router
app.include_router(api_router, prefix="/api")

@app.get("/api/health", tags=["health"])
async def health_check():
    return {"status": "ok"}
