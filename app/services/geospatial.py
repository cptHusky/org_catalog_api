from sqlalchemy import select, func, cast
from sqlalchemy.orm import Session
from geoalchemy2 import Geometry
from app.models.organization import Organization
from app.models.building import Building

def orgs_within_radius(session: Session, lat: float, lon: float, radius_m: float):
    geom = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
    q = (
        select(Organization)
        .join(Building, Organization.building_id == Building.id)
        .where(func.ST_DWithin(Building.location, cast(geom, Building.location.type), radius_m))
    )
    return [row[0] for row in session.execute(q).all()]

def orgs_in_bbox(session: Session, min_lat: float, min_lon: float, max_lat: float, max_lon: float):
    envelope = func.ST_MakeEnvelope(min_lon, min_lat, max_lon, max_lat, 4326)
    q = (
        select(Organization)
        .join(Building, Organization.building_id == Building.id)
        .where(func.ST_Within(cast(Building.location, Geometry(srid=4326)), envelope))
    )
    return [row[0] for row in session.execute(q).all()]
