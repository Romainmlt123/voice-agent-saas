"""
Health check routes.
"""

from fastapi import APIRouter
from app.core.database import check_db_connection
from datetime import datetime

router = APIRouter()


@router.get("/")
async def health_check():
    """
    Root health check endpoint.
    Returns service status and basic information.
    """
    return {
        "status": "healthy",
        "service": "voice-agent-saas",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/health")
async def detailed_health():
    """
    Detailed health check with database status.
    """
    db_healthy = check_db_connection()

    return {
        "status": "healthy" if db_healthy else "degraded",
        "service": "voice-agent-saas",
        "version": "1.0.0",
        "checks": {
            "database": "healthy" if db_healthy else "unhealthy",
        },
        "timestamp": datetime.utcnow().isoformat(),
    }
