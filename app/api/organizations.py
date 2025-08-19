from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import select, func
from typing import List
from app.api.deps import verify_api_key, get_db
from app.models.organization import Organization
from app.models.activity import Activity
from app.schemas.organization import OrganizationOut, OrganizationListItem
from app.services.activity_tree import descendant_ids
from app.services.geospatial import orgs_within_radius, orgs_in_bbox

router = APIRouter(prefix="/organizations", tags=["organizations"], dependencies=[Depends(verify_api_key)])

@router.get("", response_model=List[OrganizationListItem])
def list_orgs(
    building_id: int | None = None,
    activity_id: int | None = None,
    name: str | None = Query(default=None, description="Search by name ILIKE"),
    db: Session = Depends(get_db)
):
    stmt = select(Organization)
    if building_id is not None:
        stmt = stmt.where(Organization.building_id == building_id)
    if activity_id is not None:
        ids = descendant_ids(db, activity_id)
        stmt = stmt.join(Organization.activities).where(Activity.id.in_(ids))
    if name:
        stmt = stmt.where(func.lower(Organization.name).like(f"%{name.lower()}%"))
    rows = db.execute(stmt).scalars().all()
    return rows

@router.get("/by-activity/{activity_id}", response_model=List[OrganizationListItem])
def orgs_by_activity(activity_id: int, db: Session = Depends(get_db)):
    ids = descendant_ids(db, activity_id)
    stmt = (
        select(Organization)
        .join(Organization.activities)
        .where(Activity.id.in_(ids))
        .distinct()
    )
    return db.execute(stmt).scalars().all()

@router.get("/near", response_model=List[OrganizationListItem])
def orgs_near(lat: float, lon: float, radius_m: float = Query(1000, ge=0), db: Session = Depends(get_db)):
    return orgs_within_radius(db, lat, lon, radius_m)

@router.get("/in-bbox", response_model=List[OrganizationListItem])
def orgs_in_rect(min_lat: float, min_lon: float, max_lat: float, max_lon: float, db: Session = Depends(get_db)):
    return orgs_in_bbox(db, min_lat, min_lon, max_lat, max_lon)

@router.get("/{org_id}", response_model=OrganizationOut)
def get_org(org_id: int, db: Session = Depends(get_db)):
    org = db.execute(
        select(Organization)
        .options(
            joinedload(Organization.building),
            selectinload(Organization.activities),
            selectinload(Organization.phones),
        )
        .where(Organization.id == org_id)
    ).scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org
