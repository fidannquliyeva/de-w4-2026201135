# Süni intellektdən istifadə

**Alət:** Claude Code (Claude Opus 5.5)

| Harada | Necə istifadə olunub |
|---|---|
| `src/`, `dags/`, `tests/` | Kodu tapşırığın tələblərinə əsasən Claude yazıb |
| Mühit | Python 3.12 və Airflow-u Claude quraşdırıb |
| Yoxlama | Testləri, təkrar run-ı və backfill-i Claude işə salıb, gold nəticələrini mock API-nin kodu ilə tutuşdurub |
| `REPORT.md`, `DECISIONS.md` | Mətni Claude hazırlayıb, rəqəmlər `logs/pipeline.log` və gold cədvəlindən götürülüb |

Claude-un iştirak etdiyi commit-lərdə `Co-Authored-By: Claude` qeydi var.
