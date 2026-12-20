"""Transform: bronze (xam JSON) -> silver (təmiz Parquet) -> gold (günlük göstəricilər)."""
import json

import pandas as pd

from config import BRONZE, GOLD, SILVER, get_logger

log = get_logger()

PM25_LIMIT = 35


def to_silver(day):
    """Xam səhifələri birləşdirir, tipləri düzəldir və Parquet yazır."""
    items = []
    for file in (BRONZE / day).glob("page_*.json"):
        items += json.loads(file.read_text(encoding="utf-8"))["items"]
    if not items:
        raise ValueError(f"{day}: bronze qatında data yoxdur")

    df = pd.DataFrame(items)
    df["ts"] = pd.to_datetime(df["ts"])
    df = df.astype({"sensor": "string", "city": "string",
                    "temp_c": "float64", "pm25": "float64"})
    df = df.drop_duplicates(["sensor", "ts"]).sort_values(["sensor", "ts"])

    SILVER.mkdir(exist_ok=True)
    df.to_parquet(SILVER / f"{day}.parquet", index=False)
    return df


def to_gold(df, day):
    """Hər sensor və gün üçün: orta temperatur, maksimum PM2.5, PM2.5 > 35 olan saatlar."""
    gold = (
        df.assign(day=day, over=df["pm25"] > PM25_LIMIT)
        .groupby(["sensor", "day"], as_index=False)
        .agg(city=("city", "first"), avg_temp_c=("temp_c", "mean"),
             max_pm25=("pm25", "max"), hours_over_35=("over", "sum"))
    )
    gold["avg_temp_c"] = gold["avg_temp_c"].round(2)

    GOLD.mkdir(exist_ok=True)
    gold.to_parquet(GOLD / f"{day}.parquet", index=False)
    return gold


def transform(day):
    silver = to_silver(day)
    gold = to_gold(silver, day)
    log.info("TRANSFORM day=%s silver_rows=%s gold_rows=%s", day, len(silver), len(gold))
    return len(gold)
