"""Load: günlük göstəriciləri SQLite-dakı gold cədvəlinə yazır."""
import sqlite3
from contextlib import closing

import pandas as pd

from config import GOLD, get_logger

log = get_logger()

DB_FILE = GOLD / "gold.db"

CREATE = """
CREATE TABLE IF NOT EXISTS gold (
    sensor        TEXT    NOT NULL,
    day           TEXT    NOT NULL,
    city          TEXT    NOT NULL,
    avg_temp_c    REAL    NOT NULL,
    max_pm25      REAL    NOT NULL,
    hours_over_35 INTEGER NOT NULL,
    PRIMARY KEY (sensor, day)
)"""

# Upsert: (sensor, day) artıq varsa, yeni sətir yaratmır, mövcud sətri yeniləyir
UPSERT = """
INSERT INTO gold (sensor, day, city, avg_temp_c, max_pm25, hours_over_35)
VALUES (:sensor, :day, :city, :avg_temp_c, :max_pm25, :hours_over_35)
ON CONFLICT (sensor, day) DO UPDATE SET
    city = excluded.city,
    avg_temp_c = excluded.avg_temp_c,
    max_pm25 = excluded.max_pm25,
    hours_over_35 = excluded.hours_over_35"""


def load(day):
    rows = pd.read_parquet(GOLD / f"{day}.parquet").to_dict("records")
    # "with db" = bir tranzaksiya: ya bütün sətirlər yazılır, ya heç biri
    with closing(sqlite3.connect(DB_FILE, timeout=30)) as db, db:
        db.execute(CREATE)
        db.executemany(UPSERT, rows)
        total = db.execute("SELECT COUNT(*) FROM gold").fetchone()[0]
    log.info("LOAD day=%s rows=%s table_count=%s", day, len(rows), total)
    return total
