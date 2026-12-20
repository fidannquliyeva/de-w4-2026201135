"""Retry: hansı xətada təkrar etmək və nə qədər gözləmək."""
import random
import time

import requests

from config import TIMEOUT, get_logger

log = get_logger()

MAX_ATTEMPTS = 6   # ilk sorğu + ən çoxu 5 təkrar
BASE_DELAY = 0.5   # saniyə
MAX_DELAY = 30     # bir gözləmənin backoff hissəsinin yuxarı həddi
RETRY_STATUSES = {429, 500, 502, 503, 504}


def backoff(attempt):
    """Eksponensial backoff + tam jitter: 0 ilə 0.5, 1, 2, 4... arasında təsadüfi."""
    return random.uniform(0, min(MAX_DELAY, BASE_DELAY * 2 ** (attempt - 1)))


def wait_time(attempt, response=None):
    """Server Retry-After deyibsə, ən azı o qədər gözləyirik; jitter üstünə gəlir."""
    header = response.headers.get("Retry-After", "") if response is not None else ""
    server_wait = int(header) if header.isdigit() else 0
    return server_wait + backoff(attempt)


def get_with_retry(session, url, params):
    """Uğurlu cavabı qaytarır; müvəqqəti xətada təkrar edir, qalanında dərhal dayanır."""
    where = f"day={params['date']} page={params['page']}"
    for attempt in range(1, MAX_ATTEMPTS + 1):
        response = None
        try:
            response = session.get(url, params=params, timeout=TIMEOUT)
            status = response.status_code
        except (requests.Timeout, requests.ConnectionError) as error:
            status = type(error).__name__
        log.info("REQUEST %s attempt=%s status=%s", where, attempt, status)

        if response is not None and status not in RETRY_STATUSES:
            response.raise_for_status()  # məs. 404: təkrar etməyin mənası yoxdur
            return response

        if attempt < MAX_ATTEMPTS:
            wait = wait_time(attempt, response)
            log.warning("RETRY %s next_attempt=%s reason=%s wait=%.2f",
                        where, attempt + 1, status, wait)
            time.sleep(wait)

    log.error("GAVE_UP %s attempts=%s last_status=%s", where, MAX_ATTEMPTS, status)
    raise RuntimeError(f"{where}: {MAX_ATTEMPTS} cəhddən sonra alınmadı ({status})")
