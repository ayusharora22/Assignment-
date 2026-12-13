import os

from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url

load_dotenv()


class Settings:
    app_name = os.getenv("APP_NAME", "Hospital and Appointment Management System")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = int(os.getenv("DB_PORT", "3306"))
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "")
    db_name = os.getenv("DB_NAME", "hospital_db")

    @property
    def database_url(self) -> URL:
        override = os.getenv("DATABASE_URL")
        if override:
            return make_url(override)
        return URL.create(
            "mysql+pymysql",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


settings = Settings()
