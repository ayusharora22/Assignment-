from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class Project(Base):
    __tablename__ = "construction_projects"

    project_id: Mapped[int] = mapped_column(primary_key=True)
    project_name: Mapped[str] = mapped_column(String(120))
    location: Mapped[str] = mapped_column(String(120))
    project_manager: Mapped[str] = mapped_column(String(120))
    budget: Mapped[float] = mapped_column(Float)
    completion_percentage: Mapped[int] = mapped_column(Integer)
