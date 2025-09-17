from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import process

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Dokayi - IRDP Dissertation Format Converter",
    description="A FastAPI backend for converting Word documents to LaTeX following IRDP dissertation guidelines",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(process.router)


@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Welcome to Dokayi - IRDP Dissertation Format Converter",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
