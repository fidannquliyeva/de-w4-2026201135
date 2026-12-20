"""Pipeline-ı terminaldan işə salır: python src/pipeline.py 2026-11-03"""
import sys
from datetime import date

from extract import extract
from load import load
from transform import transform


def run(day):
    date.fromisoformat(day)  # səhv tarix formatında dərhal dayanır
    extract(day)
    transform(day)
    return load(day)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("İstifadə: python src/pipeline.py YYYY-MM-DD")
    print("COUNT(*) =", run(sys.argv[1]))
