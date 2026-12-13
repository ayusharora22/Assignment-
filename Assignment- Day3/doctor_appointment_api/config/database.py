from fastapi import HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config.logger import get_logger
from config.settings import settings

log = get_logger("database")

DB_URL = settings.database_url
engine_options = {"pool_pre_ping": True}
if DB_URL.get_backend_name() == "sqlite":
    engine_options["connect_args"] = {"check_same_thread": False}

engine = create_engine(DB_URL, **engine_options)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def create_database_if_missing() -> None:
    """Create the MySQL schema on first start so only the server has to exist."""
    if DB_URL.get_backend_name() != "mysql":
        return
    schema = DB_URL.database.replace("`", "")
    server_engine = create_engine(DB_URL.set(database=None))
    try:
        with server_engine.begin() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{schema}`"))
    except SQLAlchemyError as exc:
        log.error("Could not create database %s: %s", schema, exc.__class__.__name__)
        raise
    finally:
        server_engine.dispose()


def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def commit_session(db: Session, action: str) -> None:
    """Commit, or roll back and translate database errors into HTTP errors."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        log.warning("Integrity error while %s: %s", action, exc.orig)
        raise HTTPException(status_code=409, detail="Request conflicts with existing data") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        log.error("Database error while %s: %s", action, exc.__class__.__name__)
        raise HTTPException(status_code=500, detail="Internal database error") from exc
