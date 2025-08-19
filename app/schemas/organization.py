from pydantic import BaseModel
from typing import List
from .building import BuildingOut
from .activity import ActivityOut

class PhoneOut(BaseModel):
    phone: str
    model_config = {'from_attributes': True}

class OrganizationBase(BaseModel):
    id: int
    name: str

    model_config = {'from_attributes': True}

class OrganizationOut(OrganizationBase):
    building: BuildingOut
    activities: List[ActivityOut]
    phones: List[PhoneOut]

class OrganizationListItem(BaseModel):
    id: int
    name: str
    building_id: int

    model_config = {'from_attributes': True}
