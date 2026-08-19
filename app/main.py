"""Main entry point for AegisNet AI FastAPI application.

Provides sanitized error handling, CORS headers, static UI mounting,
and Cloud Run health check endpoints.
"""

import os
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.routes_journey import router as journey_router
from app.api.routes_sos import router as sos_router
from app.api.routes_ai import router as ai_router
from app.api.routes_hazard import router as hazard_router
from app.api.routes_places import router as places_router

# Initialize FastAPI Application with metadata
app = FastAPI(
    title="AegisNet AI: Personal Safety Companion",
    description="Context-Aware Personal Safety Companion & Automated Distress Escalation System.",
    version="1.0.0",
    docs_url="/docs" if settings.debug else "/docs",
    redoc_url="/redoc" if settings.debug else None
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Modular API Routers
app.include_router(journey_router)
app.include_router(sos_router)
app.include_router(ai_router)
app.include_router(hazard_router)
app.include_router(places_router)


# Global Exception Handler returning sanitized error messages (Tier 2 Security Compliance)
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Sanitize all uncaught exceptions to prevent stack trace or secret exposure."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "A safe processing error occurred.",
            "message": "The system encountered an unexpected condition. Your safety monitoring remains active.",
            "status_code": 500
        }
    )


# Health Check Endpoints for Google Cloud Run
@app.get("/healthz", tags=["System Health"])
@app.get("/api/health", tags=["System Health"])
def health_check():
    """Liveness and readiness probe for Google Cloud Run container orchestrator."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "environment": settings.app_env,
        "version": "1.0.0"
    }


# Mount Static Files for Accessible Frontend UI
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_index():
        """Serve frontend single-page application."""
        return FileResponse(os.path.join(static_dir, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
