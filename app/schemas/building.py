from pydantic import BaseModel

class BuildingOut(BaseModel):
    id: int
    address: str
    latitude: float
    longitude: float

    model_config = {'from_attributes': True}
