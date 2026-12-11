"""Polite HTTP for sync sources: identifies itself, respects robots.txt where asked, waits between requests to the
same host, uses conditional requests, caps response size, and stops on 429."""
from __future__ import annotations

import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

from app.core.config import get_settings

MAX_BYTES = 5 * 1024 * 1024


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    body: bytes
    url: str

    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")


class RateLimited(Exception):
    """The site asked us to slow down (HTTP 429): stop this source for this run."""


class BlockedByRobots(Exception):
    """robots.txt does not allow us to fetch this URL."""


Transport = Callable[[str, dict[str, str]], Response]


def urllib_transport(url: str, headers: dict[str, str]) -> Response:
    if not url.startswith("https://"):
        raise ValueError(f"only https URLs are fetched: {url}")
    req = urllib.request.Request(url, headers=headers)  # noqa: S310 - https checked above
    try:
        with urllib.request.urlopen(req, timeout=30) as r:  # noqa: S310 - https checked above
            body = r.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise ValueError(f"response over {MAX_BYTES} bytes: {url}")
            return Response(r.status, {k.lower(): v for k, v in r.headers.items()}, body, r.geturl())
    except urllib.error.HTTPError as e:
        return Response(e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, b"", url)


def user_agent() -> str:
    s = get_settings()
    return f"PerfumeDictionaryBot/{s.app_version} (+{s.sync_contact}) python-urllib"


@dataclass
class Fetcher:
    transport: Transport = urllib_transport
    min_interval: float = 5.0
    sleep: Callable[[float], None] = time.sleep
    clock: Callable[[], float] = time.monotonic
    _last: dict[str, float] = field(default_factory=dict)
    _robots: dict[str, RobotFileParser] = field(default_factory=dict)

    def _wait(self, host: str, interval: float) -> None:
        last = self._last.get(host)
        if last is not None and (gap := interval - (self.clock() - last)) > 0:
            self.sleep(gap)
        self._last[host] = self.clock()

    def allowed(self, url: str) -> bool:
        u = urlparse(url)
        origin = f"{u.scheme}://{u.netloc}"
        if origin not in self._robots:
            rp = RobotFileParser()
            r = self.get(f"{origin}/robots.txt", check_robots=False)
            if r.status >= 400:  # no robots.txt (404) means no restrictions; 401/403 mean stay away
                rp.parse([] if r.status == 404 else ["User-agent: *", "Disallow: /"])
            else:
                rp.parse(r.text().splitlines())
            self._robots[origin] = rp
        return self._robots[origin].can_fetch(user_agent(), url)

    def get(self, url: str, *, check_robots: bool = False, etag: str | None = None,
            last_modified: str | None = None, accept: str | None = None, interval: float | None = None) -> Response:
        if not url.startswith("https://"):
            raise ValueError(f"only https URLs are fetched: {url}")
        if check_robots and not self.allowed(url):
            raise BlockedByRobots(url)
        headers = {"User-Agent": user_agent(), "Accept-Encoding": "identity"}
        if accept:
            headers["Accept"] = accept
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified
        self._wait(urlparse(url).netloc, self.min_interval if interval is None else interval)
        r = self.transport(url, headers)
        if r.status == 429:
            raise RateLimited(f"{url} (Retry-After: {r.headers.get('retry-after', 'not given')})")
        return r
