"""Routes module initialization."""

from app.routes.health import router as health_router
from app.routes.admin import router as admin_router
from app.routes.twilio import router as twilio_router

__all__ = ["health_router", "admin_router", "twilio_router"]
