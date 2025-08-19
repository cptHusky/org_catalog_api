from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from app.api.deps import verify_api_key, get_db
from app.models.activity import Activity
from app.schemas.activity import ActivityOut

router = APIRouter(prefix="/activities", tags=["activities"], dependencies=[Depends(verify_api_key)])

@router.get("", response_model=List[ActivityOut])
def list_activities(db: Session = Depends(get_db)):
    return db.execute(select(Activity)).scalars().all()

@router.get("/{activity_id}", response_model=ActivityOut)
def get_activity(activity_id: int, db: Session = Depends(get_db)):
    obj = db.execute(select(Activity).where(Activity.id == activity_id)).scalar_one_or_none()
    if not obj:
        raise HTTPException(status_code=404, detail="Activity not found")
    return obj
