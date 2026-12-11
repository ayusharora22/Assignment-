from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class Mission(Base):
    __tablename__ = "astronaut_missions"

    mission_id: Mapped[int] = mapped_column(primary_key=True)
    astronaut_name: Mapped[str] = mapped_column(String(120))
    mission_name: Mapped[str] = mapped_column(String(120))
    destination: Mapped[str] = mapped_column(String(120))
    mission_duration: Mapped[int] = mapped_column(Integer)
    mission_status: Mapped[str] = mapped_column(String(20))
