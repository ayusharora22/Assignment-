from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.model import Project
from schemas.schema import ProjectIn


def find_or_404(session: Session, project_id: int) -> Project:
    row = session.get(Project, project_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return row


def save(session: Session, row: Project) -> Project:
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def add(session: Session, payload: ProjectIn) -> Project:
    return save(session, Project(**payload.model_dump()))


def list_all(session: Session):
    return session.scalars(select(Project)).all()


def list_below_half(session: Session):
    query = select(Project).where(Project.completion_percentage < 50)
    return session.scalars(query).all()


def edit(session: Session, project_id: int, payload: ProjectIn) -> Project:
    row = find_or_404(session, project_id)
    for name, value in payload.model_dump().items():
        setattr(row, name, value)
    return save(session, row)


def remove(session: Session, project_id: int) -> None:
    session.delete(find_or_404(session, project_id))
    session.commit()
