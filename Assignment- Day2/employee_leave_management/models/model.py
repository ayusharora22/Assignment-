from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class Leave(Base):
    __tablename__ = "employee_leaves"

    leave_id: Mapped[int] = mapped_column(primary_key=True)
    employee_name: Mapped[str] = mapped_column(String(120))
    department: Mapped[str] = mapped_column(String(80))
    leave_type: Mapped[str] = mapped_column(String(50))
    number_of_days: Mapped[int] = mapped_column(Integer)
    approval_status: Mapped[str] = mapped_column(String(20))
