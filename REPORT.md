# Həftə 4: Etibarsız API-dən idempotent pipeline

**Ad, soyad:** Fidan Quliyeva · **Tələbə ID:** 2026201135 · **Qrup:** M656a

**Fərdi API:** şəhər Naxçıvan, 6 sensor (`S48-1` … `S48-6`)

## 1. API-nin kəşfi

- Bir gündə 6 sensor × 24 saat = **144 sətir** var. `per_page=20` ilə bu, **8 səhifədir** (sonuncuda 4 sətir).
- Görülən status kodları: **200**, **429** (`Retry-After: 2` başlığı ilə) və **503**.
- 9-cu səhifə xəta vermir, boş `items` siyahısı qaytarır. Ona görə pipeline natamam səhifə görəndə dayanır.

## 2. Pipeline

```
API -> bronze/<tarix>/page_<n>.json -> silver/<tarix>.parquet -> gold/gold.db (SQLite)
       extract (retry ilə)             transform                 load (upsert)
```

## 3. Logdan götürülən rəqəmlər

Mənbə: [`logs/pipeline.log`](logs/pipeline.log). Aşağıdakılar 2026-11-01 – 2026-11-07 backfill-inə aiddir (`source=airflow` sətirləri):

| Göstərici | Dəyər |
|---|---|
| Cəmi sorğu | 67 |
| Uğurlu (200) | 56 (7 gün × 8 səhifə) |
| 429 | 5 |
| 503 | 6 |
| Təkrar cəhd | 11 |
| Ən uzun gözləmə | 2.76 san (2026-11-01, səhifə 8, 429-dan sonra) |
| Bütün cəhdləri uğursuz olan səhifə | 0 |

11 xətanın hamısı təkrar cəhdlə düzəlib, heç bir səhifə itməyib. Rəqəmləri yenidən saymaq üçün:

```bash
python src/log_stats.py airflow   # yalnız backfill
python src/log_stats.py           # bütün log, terminaldan işə salınmalar daxil
```

## 4. İdempotentlik sübutu

2026-11-03 günü terminaldan iki dəfə işə salınıb, sonra backfill onu üçüncü dəfə emal edib:

| İşə salınma | Yazılan sətir | `COUNT(*)` |
|---|---|---|
| 1-ci (terminal) | 6 | 6 |
| 2-ci (terminal) | 6 | **6** |
| Backfill, 11-03-dən əvvəl | | 18 |
| Backfill, 11-03-dən sonra | 6 | **18** |

Backfill-dən sonra cədvəldə 6 sensor × 7 gün = **42 sətir** var. Upsert əlavə edilməzdən əvvəl eyni yoxlamada `COUNT(*)` 6-dan 12-yə qalxmışdı.

Backfill-dən sonra 2026-11-03 terminaldan yenə iki dəfə işə salınıb, say hər dəfə 42 qalıb:

![Eyni gün iki dəfə, COUNT(*) = 42](screenshots/01-idempotency.png)

## 5. Gold nəticələri

PM2.5 > 35 olan saatların ən çox sayı **8-dir** və dörd (sensor, gün) cütündə təkrarlanır:

| Sensor | Gün | Orta temp. (°C) | Maks. PM2.5 | Saat (> 35) |
|---|---|---|---|---|
| **S48-3** | **2026-11-01** | 9.48 | **64.8** | **8** |
| S48-3 | 2026-11-04 | 14.18 | 52.6 | 8 |
| S48-2 | 2026-11-01 | 13.23 | 49.6 | 8 |
| S48-4 | 2026-11-02 | 11.98 | 45.9 | 8 |

Bərabərlikdə maksimum PM2.5-ə baxsaq, birinci yerdə **S48-3, 2026-11-01** gəlir. 64.8 həm də bütün həftənin ən yüksək dəyəridir.

<details>
<summary>Bütün 42 sətir</summary>

| Sensor | Gün | Orta temp. (°C) | Maks. PM2.5 | Saat (> 35) |
|---|---|---|---|---|
| S48-1 | 2026-11-01 | 12.78 | 52.3 | 6 |
| S48-2 | 2026-11-01 | 13.23 | 49.6 | 8 |
| S48-3 | 2026-11-01 | 9.48 | 64.8 | 8 |
| S48-4 | 2026-11-01 | 11.9 | 51.5 | 5 |
| S48-5 | 2026-11-01 | 11.62 | 42.4 | 2 |
| S48-6 | 2026-11-01 | 11.92 | 46.9 | 4 |
| S48-1 | 2026-11-02 | 11.54 | 43.7 | 5 |
| S48-2 | 2026-11-02 | 11.52 | 48.5 | 4 |
| S48-3 | 2026-11-02 | 12.28 | 43.4 | 7 |
| S48-4 | 2026-11-02 | 11.98 | 45.9 | 8 |
| S48-5 | 2026-11-02 | 13.45 | 53.3 | 6 |
| S48-6 | 2026-11-02 | 11.52 | 51.7 | 6 |
| S48-1 | 2026-11-03 | 10.65 | 43.9 | 6 |
| S48-2 | 2026-11-03 | 10.85 | 59.8 | 7 |
| S48-3 | 2026-11-03 | 10.86 | 47.4 | 4 |
| S48-4 | 2026-11-03 | 13.52 | 38.3 | 5 |
| S48-5 | 2026-11-03 | 13.32 | 50.3 | 6 |
| S48-6 | 2026-11-03 | 12.05 | 52.5 | 3 |
| S48-1 | 2026-11-04 | 10.86 | 54.2 | 5 |
| S48-2 | 2026-11-04 | 12.3 | 47.2 | 1 |
| S48-3 | 2026-11-04 | 14.18 | 52.6 | 8 |
| S48-4 | 2026-11-04 | 12.32 | 40.8 | 7 |
| S48-5 | 2026-11-04 | 12.98 | 52.0 | 5 |
| S48-6 | 2026-11-04 | 9.5 | 53.8 | 5 |
| S48-1 | 2026-11-05 | 14.69 | 44.9 | 7 |
| S48-2 | 2026-11-05 | 12.78 | 32.4 | 0 |
| S48-3 | 2026-11-05 | 13.76 | 44.9 | 7 |
| S48-4 | 2026-11-05 | 10.9 | 46.2 | 3 |
| S48-5 | 2026-11-05 | 12.44 | 49.1 | 2 |
| S48-6 | 2026-11-05 | 10.79 | 54.7 | 7 |
| S48-1 | 2026-11-06 | 12.45 | 47.7 | 5 |
| S48-2 | 2026-11-06 | 11.88 | 46.1 | 7 |
| S48-3 | 2026-11-06 | 11.01 | 48.0 | 7 |
| S48-4 | 2026-11-06 | 13.2 | 45.3 | 4 |
| S48-5 | 2026-11-06 | 13.66 | 46.3 | 5 |
| S48-6 | 2026-11-06 | 10.0 | 54.6 | 6 |
| S48-1 | 2026-11-07 | 14.1 | 52.9 | 3 |
| S48-2 | 2026-11-07 | 13.55 | 46.3 | 3 |
| S48-3 | 2026-11-07 | 9.2 | 48.9 | 7 |
| S48-4 | 2026-11-07 | 11.35 | 46.2 | 7 |
| S48-5 | 2026-11-07 | 10.55 | 53.3 | 5 |
| S48-6 | 2026-11-07 | 12.32 | 41.1 | 4 |
</details>

## 6. Sınanan alətlər

**`curl -i`** ilə 20 sorğu göndərdim: 18 dəfə 200, 1 dəfə 503 və 1 dəfə 429 (`Retry-After: 2` ilə) gəldi.

> 429 o deməkdir ki, çox sayda sorğu göndərilib və sistem limit qoyub. 503 isə serverin müvəqqəti olaraq sorğulara cavab verə bilməməsidir.

**`jq`** ilə 8-ci səhifənin sətirlərini saydım: 4.

> Ümumi 144 sətir var. İlk 7 səhifədə 140 sətir yerləşir, ona görə sonuncu 8-ci səhifədə cəmi 4 sətir qalır.

![curl və jq nəticəsi](screenshots/06-curl-jq.png)

## 7. Airflow

DAG: [`week4_2026201135`](dags/week4_2026201135.py)

**Qraf görünüşü**
![extract, transform, load](screenshots/02-airflow-graph.png)

**Backfill: 7 uğurlu run**
![7 uğurlu run](screenshots/03-airflow-runs.png)

**2026-11-01 `extract` taskının logu**
![Task logu](screenshots/04-airflow-task-log.png)

## 8. Mənim təcrübəm: retry sayını azaltmaq

`src/retry.py`-də `MAX_ATTEMPTS`-i müvəqqəti 6-dan 2-yə endirdim və 2026-11-03 gününü 10 dəfə işə saldım. 8 run uğurlu oldu, 2 run dayandı (`logs/pipeline.log`-da `GAVE_UP` sətirləri).

> Retry sayını 6-dan 2-yə endirəndən sonra pipeline daha tez dayandı. Page 7 və page 2-də 503 xətası yarandı və 2 cəhddən sonra sorğular dayandırıldı. Nəticədə bazadakı məlumat sayı dəyişmədi və 42 olaraq qaldı.

![2 cəhdlə 10 run](screenshots/05-retry-experiment.png)

## 9. İşə salmaq

```bash
python mock_api_w4.py 2026201135          # 1-ci terminal

python3.12 -m venv .venv                  # 2-ci terminal (Airflow 3.4.1 Python 3.15-də işləmir)
.venv/bin/pip install -r requirements.txt \
  -c https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt
.venv/bin/python src/pipeline.py 2026-11-03

source airflow_env.sh && airflow standalone   # 3-cü terminal, UI: http://localhost:8080

source airflow_env.sh                         # 4-cü terminal
airflow dags unpause week4_2026201135
airflow backfill create --dag-id week4_2026201135 --from-date 2026-11-01 --to-date 2026-11-07
```
