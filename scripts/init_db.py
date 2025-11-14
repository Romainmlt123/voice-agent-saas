#!/usr/bin/env python3
"""
Database initialization script.
Creates all tables defined in SQLAlchemy models.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import init_db
from app.core.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


def main():
    """Initialize database tables."""
    logger.info("Starting database initialization...")

    try:
        init_db()
        logger.info("✅ Database tables created successfully!")
        logger.info("Tables created: business_profiles, call_sessions")
        return 0

    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
