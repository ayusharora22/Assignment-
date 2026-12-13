import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "application.log"
FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"

_configured = False


def _configure():
    global _configured
    if _configured:
        return
    LOG_DIR.mkdir(exist_ok=True)

    root = logging.getLogger("app")
    root.setLevel(logging.INFO)
    formatter = logging.Formatter(FORMAT)

    to_file = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    to_file.setFormatter(formatter)
    to_console = logging.StreamHandler()
    to_console.setFormatter(formatter)

    root.addHandler(to_file)
    root.addHandler(to_console)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    _configure()
    return logging.getLogger(f"app.{name}")
