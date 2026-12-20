"""Hesabatın rəqəmlərini logs/pipeline.log faylından sayır.

python src/log_stats.py           -> bütün log
python src/log_stats.py airflow   -> yalnız Airflow run-ları
"""
import re
import sys

from config import LOG_FILE


def stats(source=None):
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    if source:
        lines = [line for line in lines if f" source={source} " in line]
    requests = [line for line in lines if " REQUEST " in line]
    retries = [line for line in lines if " RETRY " in line]
    waits = [float(re.search(r"wait=([\d.]+)", line)[1]) for line in retries]
    return {
        "sorğu": len(requests),
        "200": sum("status=200" in line for line in requests),
        "429": sum("status=429" in line for line in requests),
        "503": sum("status=503" in line for line in requests),
        "təkrar cəhd": len(retries),
        "ən uzun gözləmə (san)": max(waits, default=0),
        "tam uğursuz səhifə": sum(" GAVE_UP " in line for line in lines),
    }


if __name__ == "__main__":
    for name, value in stats(*sys.argv[1:2]).items():
        print(f"{name}: {value}")
