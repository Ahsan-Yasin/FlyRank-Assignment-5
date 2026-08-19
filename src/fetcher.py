"""
Stage 1 & Stage 5: fetch a URL politely, with a cache and a couple of survival rules.

Rules:
- Every real request sends an honest user-agent and has a timeout.
- We check the status code before doing anything else with the response.
- 200 -> saved to cache, returned as a success.
- 404 / 403 -> NOT retried (the page doesn't exist, or the site said no).
- 5xx / timeout -> retried once, then given up on.
- A cached page is read straight off disk: no network call, no delay.
"""
import hashlib
import os
import time

import requests
from requests.exceptions import RequestException, Timeout

from . import config


class FetchResult:
    def __init__(self, url, html, status_code, from_cache, error=None):
        self.url = url
        self.html = html
        self.status_code = status_code
        self.from_cache = from_cache
        self.error = error

    @property
    def ok(self):
        return self.html is not None and self.status_code == 200


def _cache_path_for(url: str, hint: str | None) -> str:
    name = hint if hint else hashlib.md5(url.encode("utf-8")).hexdigest()
    return os.path.join(config.CACHE_DIR, f"{name}.html")


def fetch(url: str, cache_hint: str | None = None) -> FetchResult:
    os.makedirs(config.CACHE_DIR, exist_ok=True)
    path = _cache_path_for(url, cache_hint)

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            html = f.read()
        print(f"CACHE HIT  {url}  ({len(html)} bytes)")
        return FetchResult(url=url, html=html, status_code=200, from_cache=True)

    attempts = 0
    last_error = None

    while attempts <= config.MAX_RETRIES:
        attempts += 1
        try:
            resp = requests.get(
                url,
                headers={"User-Agent": config.USER_AGENT},
                timeout=config.TIMEOUT_SECONDS,
            )
        except (Timeout, RequestException) as exc:
            last_error = str(exc)
            print(f"FETCH ERROR  {url}  attempt {attempts}  ({last_error})")
            time.sleep(config.DELAY_SECONDS)
            continue

        status = resp.status_code

        if status == 200:
            with open(path, "w", encoding="utf-8") as f:
                f.write(resp.text)
            print(f"FETCH      {url}  status=200  ({len(resp.text)} bytes)")
            time.sleep(config.DELAY_SECONDS)
            return FetchResult(url=url, html=resp.text, status_code=200, from_cache=False)

        if status in (404, 403):
            print(f"FETCH      {url}  status={status}  (not retrying)")
            time.sleep(config.DELAY_SECONDS)
            return FetchResult(url=url, html=None, status_code=status, from_cache=False,
                                error=f"HTTP {status}")

        if 500 <= status < 600:
            last_error = f"HTTP {status}"
            print(f"FETCH      {url}  status={status}  (will retry)")
            time.sleep(config.DELAY_SECONDS)
            continue

        print(f"FETCH      {url}  status={status}  (unexpected, not retrying)")
        time.sleep(config.DELAY_SECONDS)
        return FetchResult(url=url, html=None, status_code=status, from_cache=False,
                            error=f"HTTP {status}")

    return FetchResult(url=url, html=None, status_code=None, from_cache=False, error=last_error)
