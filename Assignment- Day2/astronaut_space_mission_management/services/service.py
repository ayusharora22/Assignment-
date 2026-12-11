from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.model import Mission
from schemas.schema import MissionIn


def find_or_404(session: Session, mission_id: int) -> Mission:
    row = session.get(Mission, mission_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Mission not found")
    return row


def save(session: Session, row: Mission) -> Mission:
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def add(session: Session, payload: MissionIn) -> Mission:
    return save(session, Mission(**payload.model_dump()))


def list_all(session: Session):
    return session.scalars(select(Mission)).all()


def list_active(session: Session):
    query = select(Mission).where(Mission.mission_status == "Active")
    return session.scalars(query).all()


def edit(session: Session, mission_id: int, payload: MissionIn) -> Mission:
    row = find_or_404(session, mission_id)
    for name, value in payload.model_dump().items():
        setattr(row, name, value)
    return save(session, row)


def remove(session: Session, mission_id: int) -> None:
    session.delete(find_or_404(session, mission_id))
    session.commit()
