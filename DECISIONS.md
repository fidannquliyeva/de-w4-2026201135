# Qərar jurnalı

## 1. Retry sayı və gecikmə

**Qərar:** ən çoxu 6 cəhd. Gözləmə: `Retry-After` (varsa) + 0 ilə `min(30, 0.5 × 2^(cəhd−1))` saniyə arasında təsadüfi vaxt.

**Səbəb:** bu ID-də hər sorğunun xəta ehtimalı 20%-dir. 6 cəhdin hamısının uğursuz olma ehtimalı 0.2⁶ ≈ 0.006%-dir. Eksponensial artım serverə özünə gəlməyə vaxt verir, jitter isə çoxlu klientin eyni anda təkrar sorğu göndərməsinin qarşısını alır.

**Rədd edilən alternativ:** sabit 2 saniyə gözləmək. Minlərlə klient eyni anda xəta alsa, hamısı 2 saniyədən sonra yenə eyni anda qayıdar və serveri təkrar yükləyər.

## 2. Hansı xətada təkrar etmək

**Qərar:** 429, 500, 502, 503, 504, timeout və qoşulma xətasında təkrar edirik. 404 kimi qalan xətalarda dərhal dayanırıq.

**Səbəb:** birincilər müvəqqətidir. 404 isə sorğunun özünün səhv olduğunu göstərir və təkrar etməklə düzəlmir.

**Rədd edilən alternativ:** hər xətada təkrar etmək. Səhv ünvan kimi problemlər gec üzə çıxar və boş yerə vaxt gedər.

## 3. İdempotentlik üsulu

**Qərar:** gold cədvəlində `PRIMARY KEY (sensor, day)` və `INSERT … ON CONFLICT DO UPDATE`.

**Səbəb:** təkrar run yeni sətir yaratmır, mövcud sətri yeniləyir. Qaydanı bazanın özü qoruyur. Upsert-siz eyni günü iki dəfə işə salanda `COUNT(*)` 6-dan 12-yə qalxmışdı, indi 6 qalır.

**Rədd edilən alternativ 1:** `DELETE` + `INSERT`. Tranzaksiya düzgün qurulmasa, arada xəta olanda günün datası itə bilər.

**Rədd edilən alternativ 2:** `ON CONFLICT DO NOTHING`. Mənbədə data düzəldilsə, köhnə dəyər cədvəldə qalardı.

## 4. Partisiyalama

**Qərar:** bronze və silver günə görə bölünür: `bronze/<tarix>/`, `silver/<tarix>.parquet`.

**Səbəb:** Airflow-da bir run bir gündür (`ds`). Bir günü yenidən işlətmək yalnız həmin günün fayllarını əvəz edir. Bronze əvvəlcə `.tmp` qovluğuna yazılır və yalnız bütün səhifələr gələndən sonra əvəzlənir, ona görə yarımçıq gün transform-a düşmür.

**Rədd edilən alternativ:** sensora görə bölmək. Onda hər gün bütün sensorların fayllarını dəyişmək lazım gələrdi.

## 5. Baza: SQLite

**Qərar:** gold cədvəli SQLite-dadır, DAG-da `max_active_runs=1`.

**Səbəb:** ayrıca server tələb etmir, `ON CONFLICT` dəstəkləyir və 42 sətir üçün kifayətdir. SQLite eyni anda bir yazan prosesə icazə verdiyi üçün run-lar növbə ilə gedir.

**Rədd edilən alternativ:** PostgreSQL. Paralel yazmaq lazım olsaydı daha uyğun olardı, burada isə əlavə quraşdırma deməkdir.
