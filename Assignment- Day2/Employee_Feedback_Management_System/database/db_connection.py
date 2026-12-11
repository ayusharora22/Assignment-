from os import getenv

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

load_dotenv()

DB_URL = getenv("DATABASE_URL", "sqlite:///./employee_feedback.db")
options = {}
if DB_URL.startswith("sqlite"):
    options["connect_args"] = {"check_same_thread": False}

engine = create_engine(DB_URL, **options)


class Base(DeclarativeBase):
    pass


def get_session():
    with Session(engine) as session:
        yield session
