from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.activity import Activity

def descendant_ids(session: Session, root_activity_id: int) -> list[int]:
    a = Activity
    base = select(a.id, a.parent_id, a.depth).where(a.id == root_activity_id)
    cte = base.cte(name="activity_tree", recursive=True)
    rec = select(a.id, a.parent_id, a.depth).where(a.parent_id == cte.c.id)
    cte = cte.union_all(rec)
    ids = [row.id for row in session.execute(select(cte.c.id)).all()]
    return ids
