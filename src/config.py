"""Bütün parametrlər bir yerdə. Müdafiədə retry parametrlərini burada dəyişmək olar."""
import logging
import os
from pathlib import Path

STUDENT_ID = "2026201135"
ROOT = Path(__file__).resolve().parents[1]
API_URL = "http://localhost:8000/v1/readings"
PER_PAGE = 20
TIMEOUT = (3, 10)  # saniyə: (qoşulma, cavabı gözləmə)

BRONZE, SILVER, GOLD = ROOT / "bronze", ROOT / "silver", ROOT / "gold"
LOG_FILE = ROOT / "logs" / "pipeline.log"


def get_logger():
    """Logu həm fayla, həm də ekrana (Airflow-da task loguna) yazır."""
    log = logging.getLogger("week4")
    if not any(isinstance(h, logging.FileHandler) for h in log.handlers):
        LOG_FILE.parent.mkdir(exist_ok=True)
        # source=cli və ya airflow: hesabatda işə salınmaları ayırmaq üçün
        source = os.getenv("PIPELINE_SOURCE", "cli")
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            f"%(asctime)s %(levelname)s source={source} %(message)s"))
        log.addHandler(handler)
        log.setLevel(logging.INFO)
    return log
