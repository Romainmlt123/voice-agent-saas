"""
Admin routes for business profile management.
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.core.config import settings
from app.core.logging import get_logger
from app.models.business import BusinessProfile

logger = get_logger(__name__)
router = APIRouter(prefix="/admin", tags=["admin"])


# Pydantic schemas for request/response
class BusinessContextSchema(BaseModel):
    """Schema for business context."""

    type: Optional[str] = None
    hours: Optional[str] = None
    services: Optional[str] = None
    booking: Optional[bool] = False
    additional_info: Optional[dict] = {}


class CreateBusinessProfileSchema(BaseModel):
    """Schema for creating a business profile."""

    business_name: str
    phone_number: str
    voice_id: str = "21m00Tcm4TlvDq8ikWAM"
    system_prompt: str = "Tu es un assistant vocal professionnel et chaleureux."
    context: BusinessContextSchema


class UpdateBusinessProfileSchema(BaseModel):
    """Schema for updating a business profile."""

    business_name: Optional[str] = None
    voice_id: Optional[str] = None
    system_prompt: Optional[str] = None
    context: Optional[BusinessContextSchema] = None
    active: Optional[bool] = None


class BusinessProfileResponse(BaseModel):
    """Schema for business profile response."""

    id: str
    business_name: str
    phone_number: str
    voice_id: str
    system_prompt: str
    context: dict
    active: bool
    created_at: str
    updated_at: str


def verify_admin_key(authorization: Optional[str] = Header(None)) -> bool:
    """
    Verify admin API key from Authorization header.

    Args:
        authorization: Authorization header value

    Returns:
        True if authorized

    Raises:
        HTTPException: If unauthorized
    """
    if not authorization:
        logger.warning("Missing authorization header")
        raise HTTPException(status_code=401, detail="Missing authorization header")

    # Expected format: "Bearer YOUR_API_KEY"
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")

        if token != settings.admin_api_key:
            logger.warning("Invalid API key attempt")
            raise HTTPException(status_code=403, detail="Invalid API key")

        return True

    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header format")


@router.post("/business", response_model=BusinessProfileResponse)
async def create_business_profile(
    profile: CreateBusinessProfileSchema,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_admin_key),
):
    """
    Create a new business profile.

    Requires admin authentication.
    """
    try:
        # Check if phone number already exists
        existing = db.query(BusinessProfile).filter(BusinessProfile.phone_number == profile.phone_number).first()

        if existing:
            logger.warning(f"Phone number already exists: {profile.phone_number}")
            raise HTTPException(status_code=400, detail="Phone number already registered")

        # Create new business profile
        new_profile = BusinessProfile(
            business_name=profile.business_name,
            phone_number=profile.phone_number,
            voice_id=profile.voice_id,
            system_prompt=profile.system_prompt,
            context=profile.context.dict(),
            active=True,
        )

        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)

        logger.info(
            f"Created new business profile",
            extra={"business_id": str(new_profile.id), "business_name": new_profile.business_name},
        )

        return BusinessProfileResponse(**new_profile.to_dict())

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating business profile: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/business", response_model=List[BusinessProfileResponse])
async def list_business_profiles(
    db: Session = Depends(get_db), authorized: bool = Depends(verify_admin_key)
):
    """
    List all business profiles.

    Requires admin authentication.
    """
    try:
        profiles = db.query(BusinessProfile).all()

        return [BusinessProfileResponse(**p.to_dict()) for p in profiles]

    except Exception as e:
        logger.error(f"Error listing business profiles: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/business/{business_id}", response_model=BusinessProfileResponse)
async def get_business_profile(
    business_id: str, db: Session = Depends(get_db), authorized: bool = Depends(verify_admin_key)
):
    """
    Get a specific business profile by ID.

    Requires admin authentication.
    """
    try:
        profile = db.query(BusinessProfile).filter(BusinessProfile.id == uuid.UUID(business_id)).first()

        if not profile:
            raise HTTPException(status_code=404, detail="Business profile not found")

        return BusinessProfileResponse(**profile.to_dict())

    except HTTPException:
        raise
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid business ID format")
    except Exception as e:
        logger.error(f"Error fetching business profile: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/business/{business_id}", response_model=BusinessProfileResponse)
async def update_business_profile(
    business_id: str,
    updates: UpdateBusinessProfileSchema,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_admin_key),
):
    """
    Update a business profile.

    Requires admin authentication.
    """
    try:
        profile = db.query(BusinessProfile).filter(BusinessProfile.id == uuid.UUID(business_id)).first()

        if not profile:
            raise HTTPException(status_code=404, detail="Business profile not found")

        # Update fields if provided
        if updates.business_name:
            profile.business_name = updates.business_name

        if updates.voice_id:
            profile.voice_id = updates.voice_id

        if updates.system_prompt:
            profile.system_prompt = updates.system_prompt

        if updates.context:
            profile.context = updates.context.dict()

        if updates.active is not None:
            profile.active = updates.active

        db.commit()
        db.refresh(profile)

        logger.info(f"Updated business profile", extra={"business_id": business_id})

        return BusinessProfileResponse(**profile.to_dict())

    except HTTPException:
        raise
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid business ID format")
    except Exception as e:
        logger.error(f"Error updating business profile: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/business/{business_id}")
async def delete_business_profile(
    business_id: str, db: Session = Depends(get_db), authorized: bool = Depends(verify_admin_key)
):
    """
    Delete a business profile.

    Requires admin authentication.
    """
    try:
        profile = db.query(BusinessProfile).filter(BusinessProfile.id == uuid.UUID(business_id)).first()

        if not profile:
            raise HTTPException(status_code=404, detail="Business profile not found")

        db.delete(profile)
        db.commit()

        logger.info(f"Deleted business profile", extra={"business_id": business_id})

        return {"status": "success", "message": "Business profile deleted"}

    except HTTPException:
        raise
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid business ID format")
    except Exception as e:
        logger.error(f"Error deleting business profile: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
