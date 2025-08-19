from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.db.base import Base

class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("activities.id", ondelete="SET NULL"), nullable=True)
    depth: Mapped[int] = mapped_column(Integer, nullable=False)

    parent = relationship("Activity", remote_side=[id], backref="children")

    __table_args__ = (
        UniqueConstraint("name", "parent_id", name="uq_activity_name_parent"),
        CheckConstraint("depth >= 1 AND depth <= 3", name="ck_activity_depth_1_3"),
    )

    def __repr__(self) -> str:
        return f"<Activity id={self.id} name={self.name!r} depth={self.depth}>"
