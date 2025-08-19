from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from geoalchemy2 import Geography

class Building(Base):
    __tablename__ = "buildings"

    id: Mapped[int] = mapped_column(primary_key=True)
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    location = mapped_column(Geography(geometry_type='POINT', srid=4326), nullable=False)

    organizations = relationship("Organization", back_populates="building")

    def __repr__(self) -> str:
        return f"<Building id={self.id} address={self.address!r}>"
