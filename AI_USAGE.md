# Süni intellektdən istifadə

**Alət:** Claude Code (Claude Opus 5.5)

| Harada | Necə istifadə olunub |
|---|---|
| `src/`, `dags/`, `tests/` | Kodu tapşırığın tələblərinə əsasən Claude yazıb |
| Mühit | Python 3.12 və Airflow-u Claude quraşdırıb |
| Yoxlama | Testləri, təkrar run-ı və backfill-i Claude işə salıb, gold nəticələrini mock API-nin kodu ilə tutuşdurub |
| `REPORT.md`, `DECISIONS.md` | Mətni Claude hazırlayıb, rəqəmlər `logs/pipeline.log` və gold cədvəlindən götürülüb |

## Özüm etdiklərim

- Fərdi API üçün öz tələbə ID-mi və tapşırığın fayllarını verdim.
- Pipeline-ı terminalda 2026-11-03 üçün özüm təkrar-təkrar işə saldım və `COUNT(*)`-un 42 qaldığını yoxladım (`screenshots/01`).
- Airflow-da DAG-ın qrafını, backfill-in 7 uğurlu run-ını və `extract` taskının logunu özüm açıb yoxladım (`screenshots/02`–`04`).

## Qeyd

Claude-un iştirak etdiyi commit-lərdə `Co-Authored-By: Claude` qeydi var.
