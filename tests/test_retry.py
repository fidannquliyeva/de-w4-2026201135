"""Retry qərarlarını server olmadan yoxlayır."""
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import retry

PARAMS = {"date": "2026-11-03", "page": 1}


class FakeSession:
    """Verilmiş cavabları növbə ilə qaytarır."""
    def __init__(self, *results):
        self.results, self.calls = list(results), 0

    def get(self, *args, **kwargs):
        self.calls += 1
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        response = requests.Response()
        response.status_code = result
        if result == 429:
            response.headers["Retry-After"] = "2"
        return response


@pytest.fixture(autouse=True)
def waits(monkeypatch):
    seen = []
    monkeypatch.setattr(retry.time, "sleep", seen.append)
    monkeypatch.setattr(retry.log, "disabled", True)  # test real logu çirkləndirməsin
    return seen


def test_temporary_errors_are_retried(waits):
    session = FakeSession(503, requests.Timeout(), 200)
    assert retry.get_with_retry(session, "x", PARAMS).status_code == 200
    assert len(waits) == 2


def test_retry_after_is_respected(waits):
    retry.get_with_retry(FakeSession(429, 200), "x", PARAMS)
    assert waits[0] >= 2


def test_404_is_not_retried():
    session = FakeSession(404)
    with pytest.raises(requests.HTTPError):
        retry.get_with_retry(session, "x", PARAMS)
    assert session.calls == 1


def test_gives_up_after_max_attempts():
    session = FakeSession(*[503] * retry.MAX_ATTEMPTS)
    with pytest.raises(RuntimeError):
        retry.get_with_retry(session, "x", PARAMS)
    assert session.calls == retry.MAX_ATTEMPTS


def test_backoff_stays_under_limit():
    assert all(0 <= retry.backoff(n) <= retry.MAX_DELAY for n in range(1, 20))
