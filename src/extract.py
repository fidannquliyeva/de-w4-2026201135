"""Extract: API-nin bütün səhifələrini oxuyub xam halda bronze qatına yazır."""
import json
import shutil

import requests

from config import API_URL, BRONZE, PER_PAGE, TIMEOUT, get_logger

log = get_logger()


def fetch_page(session, day, page):
    """Bir səhifəni gətirir."""
    params = {"date": day, "page": page, "per_page": PER_PAGE}
    response = session.get(API_URL, params=params, timeout=TIMEOUT)
    log.info("REQUEST day=%s page=%s status=%s", day, page, response.status_code)
    response.raise_for_status()
    return response.json()


def iter_pages(session, day):
    """Generator: səhifələri bir-bir verir, hamısını yaddaşa yığmır."""
    page = 1
    while True:
        payload = fetch_page(session, day, page)
        if payload["items"]:
            yield page, payload
        if len(payload["items"]) < PER_PAGE:  # natamam səhifə = sonuncu səhifə
            return
        page += 1


def extract(day):
    """Günü bronze/<tarix>/page_<n>.json kimi saxlayır."""
    final, tmp = BRONZE / day, BRONZE / f"{day}.tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)

    pages = rows = 0
    with requests.Session() as session:
        for page, payload in iter_pages(session, day):
            text = json.dumps(payload, ensure_ascii=False)
            (tmp / f"page_{page}.json").write_text(text, encoding="utf-8")
            pages += 1
            rows += len(payload["items"])

    # Köhnə qovluq yalnız bütün səhifələr uğurla gələndən sonra əvəz olunur
    shutil.rmtree(final, ignore_errors=True)
    tmp.rename(final)
    log.info("EXTRACT day=%s pages=%s rows=%s", day, pages, rows)
    return rows
