from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database.db_connection import Base


class Feedback(Base):
    __tablename__ = "employee_feedback"

    feedback_id: Mapped[int] = mapped_column(primary_key=True)
    employee_name: Mapped[str] = mapped_column(String(120))
    department: Mapped[str] = mapped_column(String(80))
    feedback_category: Mapped[str] = mapped_column(String(80))
    rating: Mapped[int] = mapped_column(Integer)
    comments: Mapped[str] = mapped_column(Text)
