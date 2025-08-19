from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from app.api.deps import verify_api_key, get_db
from app.models.building import Building
from app.models.organization import Organization
from app.schemas.building import BuildingOut
from app.schemas.organization import OrganizationListItem

router = APIRouter(prefix="/buildings", tags=["buildings"], dependencies=[Depends(verify_api_key)])

@router.get("", response_model=List[BuildingOut])
def list_buildings(db: Session = Depends(get_db)):
    return db.execute(select(Building)).scalars().all()

@router.get("/{building_id}/organizations", response_model=List[OrganizationListItem])
def orgs_in_building(building_id: int, db: Session = Depends(get_db)):
    return db.execute(select(Organization).where(Organization.building_id == building_id)).scalars().all()
