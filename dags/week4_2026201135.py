"""Airflow DAG: extract -> transform -> load. Hər run bir günü (ds) emal edir."""
import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow.sdk import dag, task

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@dag(
    dag_id="week4_2026201135",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    end_date=datetime(2026, 11, 7),
    catchup=False,  # keçmiş günləri özümüz backfill ilə işə salırıq
    max_active_runs=1,  # SQLite eyni anda bir yazan prosesi sevir
    default_args={"retries": 2, "retry_delay": timedelta(seconds=10)},
    tags=["week4"],
)
def week4():
    # İmportlar taskın içindədir ki, scheduler DAG faylını tez oxusun.
    # ds = run-ın tarixi (YYYY-MM-DD), onu Airflow özü verir.
    @task(task_id="extract")
    def extract_task(ds=None):
        from extract import extract
        return extract(ds)

    @task(task_id="transform")
    def transform_task(ds=None):
        from transform import transform
        return transform(ds)

    @task(task_id="load")
    def load_task(ds=None):
        from load import load
        return load(ds)

    extract_task() >> transform_task() >> load_task()


week4()
