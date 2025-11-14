#!/usr/bin/env python3
"""
Seed script to populate database with example business profiles.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.business import BusinessProfile
from app.core.logging import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


def seed_database():
    """Add example business profiles."""
    db = SessionLocal()

    try:
        # Example 1: Restaurant
        restaurant = BusinessProfile(
            business_name="Le Petit Bistrot Parisien",
            phone_number="+33123456789",
            voice_id="21m00Tcm4TlvDq8ikWAM",
            system_prompt=(
                "Tu es l'assistant vocal du Petit Bistrot Parisien. "
                "Tu es chaleureux, professionnel et tu aides les clients à réserver une table. "
                "Tu peux aussi répondre aux questions sur le menu et les horaires."
            ),
            context={
                "type": "restaurant",
                "hours": "Ouvert du mardi au dimanche, 12h-14h30 et 19h-22h30. Fermé le lundi.",
                "services": "Cuisine française traditionnelle, spécialités de saison, menu dégustation",
                "booking": True,
                "capacity": "50 couverts",
                "special_info": "Possibilité de privatisation pour groupes (>20 personnes)",
            },
            active=True,
        )

        # Example 2: Coiffeur
        salon = BusinessProfile(
            business_name="Salon de Coiffure Élégance",
            phone_number="+33987654321",
            voice_id="EXAVITQu4vr4xnSDxMaL",  # Bella voice
            system_prompt=(
                "Tu es l'assistante du Salon Élégance. "
                "Tu es amicale, professionnelle et tu aides les clients à prendre rendez-vous. "
                "Tu peux aussi répondre aux questions sur les services et les tarifs."
            ),
            context={
                "type": "salon",
                "hours": "Ouvert du mardi au samedi, 9h-19h. Fermé dimanche et lundi.",
                "services": "Coupe femme/homme, coloration, balayage, soins capillaires, brushing",
                "booking": True,
                "pricing": "Coupe femme: 45€, Coupe homme: 30€, Coloration: à partir de 60€",
                "special_info": "Première visite: -20% sur tous les services",
            },
            active=True,
        )

        # Example 3: Cabinet médical
        clinic = BusinessProfile(
            business_name="Cabinet Médical Centre-Ville",
            phone_number="+33555123456",
            voice_id="ErXwobaYiN019PkySvjV",  # Antoni voice
            system_prompt=(
                "Tu es l'assistant du Cabinet Médical Centre-Ville. "
                "Tu es professionnel, rassurant et tu aides les patients à prendre rendez-vous. "
                "Pour les urgences, tu rediriges vers le 15."
            ),
            context={
                "type": "medical",
                "hours": "Lundi-Vendredi: 8h-19h, Samedi: 9h-13h. Fermé dimanche.",
                "services": "Consultations généralistes, vaccinations, certificats médicaux",
                "booking": True,
                "doctors": "Dr. Martin, Dr. Dubois, Dr. Laurent",
                "special_info": "Urgences: composer le 15. Téléconsultations disponibles.",
            },
            active=True,
        )

        # Check if profiles already exist
        existing = db.query(BusinessProfile).filter(
            BusinessProfile.phone_number.in_(
                ["+33123456789", "+33987654321", "+33555123456"]
            )
        ).count()

        if existing > 0:
            logger.warning("⚠️  Some example profiles already exist in database.")
            logger.info("Skipping seed to avoid duplicates.")
            return

        # Add all profiles
        db.add(restaurant)
        db.add(salon)
        db.add(clinic)

        db.commit()

        logger.info("✅ Successfully seeded database with 3 example business profiles:")
        logger.info(f"   1. {restaurant.business_name} - {restaurant.phone_number}")
        logger.info(f"   2. {salon.business_name} - {salon.phone_number}")
        logger.info(f"   3. {clinic.business_name} - {clinic.phone_number}")

    except Exception as e:
        logger.error(f"❌ Error seeding database: {e}")
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
