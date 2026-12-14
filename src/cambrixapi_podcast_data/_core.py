from __future__ import annotations

import email.message
import email.utils
import http.client
import json
import math
import os
import platform
import random
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import IO, Any, Dict, Mapping, Optional, Sequence, Tuple, Union

from ._constants import (
    API_KEY_ENV,
    DEFAULT_BASE_URL,
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    RETRY_AFTER_CAP_SECONDS,
    USER_AGENT_PREFIX,
)
from ._errors import APIConnectionError, APIError, APITimeoutError, error_from_response
from ._version import __version__

__all__ = ["DEFAULT_MAX_RETRIES", "DEFAULT_TIMEOUT", "Core"]

_HEADER_SAFE = re.compile(r"[\x21-\x7e]+")

QueryValue = Union[str, int, float, bool, Sequence[Union[str, int]], None]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: email.message.Message,
        newurl: str,
    ) -> None:
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def _socket_of(response: Any) -> Optional[socket.socket]:
    raw = getattr(getattr(response, "fp", None), "raw", None)
    sock = getattr(raw, "_sock", None)
    return sock if isinstance(sock, socket.socket) else None


def _read_body(response: Any, deadline: float) -> bytes:
    if not hasattr(response, "read1"):
        return bytes(response.read())
    sock = _socket_of(response)
    chunks = []
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise socket.timeout("timed out")
        if sock is not None:
            try:
                sock.settimeout(remaining)
            except OSError:
                sock = None
        chunk = response.read1(65536)
        if not chunk:
            break
        chunks.append(chunk)
    length = getattr(response, "length", None)
    if isinstance(length, int) and length > 0:
        raise http.client.IncompleteRead(b"".join(chunks), length)
    return b"".join(chunks)


def _serialize(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return ",".join(_serialize(item) for item in value)
    return str(value)


def _backoff(attempt: int) -> float:
    return min(0.5 * 2.0**attempt, 8.0) * (1 - random.random() * 0.25)


def _retry_after(headers: Mapping[str, str]) -> Optional[float]:
    value = headers.get("retry-after")
    if not value:
        return None
    try:
        seconds = float(value)
    except ValueError:
        seconds = None
    if seconds is not None:
        return 0.0 if math.isnan(seconds) else max(0.0, seconds)
    try:
        date = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    return max(0.0, date.timestamp() - time.time())


def _should_retry(error: APIError) -> bool:
    if error.status == 429:
        return error.code != "quota_exceeded"
    return error.status == 408 or error.status >= 500


class Core:
    base_url: str
    timeout: float
    max_retries: int

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        key = api_key or os.environ.get(API_KEY_ENV)
        if not key:
            raise ValueError(f"Missing API key: pass api_key=... or set {API_KEY_ENV}.")
        if not _HEADER_SAFE.fullmatch(key):
            raise ValueError("The API key has spaces, line breaks or other characters an HTTP header cannot carry.")
        self._api_key = key
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        if not timeout > 0:
            raise ValueError("timeout must be positive.")
        self.timeout = timeout
        self.max_retries = max_retries
        self._user_agent = f"{USER_AGENT_PREFIX}/{__version__} python/{platform.python_version()}"

    def _url(self, path: str, query: Optional[Mapping[str, QueryValue]]) -> str:
        pairs = [(name, _serialize(value)) for name, value in (query or {}).items() if value is not None and not (isinstance(value, (list, tuple)) and not value)]
        search = urllib.parse.urlencode(pairs)
        return f"{self.base_url}{path}{'?' + search if search else ''}"

    def _attempt(self, method: str, url: str, body: Optional[bytes]) -> Tuple[int, Dict[str, str], bytes]:
        headers = {"X-API-KEY": self._api_key, "Accept": "application/json", "User-Agent": self._user_agent}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=body, headers=headers, method=method)
        deadline = time.monotonic() + self.timeout
        try:
            try:
                opened = _opener.open(request, timeout=self.timeout)
            except urllib.error.HTTPError as error:
                with error:
                    source = error.fp if error.fp is not None else error
                    return error.code, {k.lower(): v for k, v in error.headers.items()}, _read_body(source, deadline)
            with opened as response:
                status = response.getcode()
                return status, {k.lower(): v for k, v in response.headers.items()}, _read_body(response, deadline)
        except (socket.timeout, TimeoutError) as error:
            raise APITimeoutError() from error
        except urllib.error.URLError as error:
            if isinstance(error.reason, (socket.timeout, TimeoutError)):
                raise APITimeoutError() from error
            raise APIConnectionError() from error
        except (OSError, http.client.HTTPException) as error:
            raise APIConnectionError() from error

    def _request(
        self,
        method: str,
        path: str,
        query: Optional[Mapping[str, QueryValue]] = None,
        body: Optional[Mapping[str, Any]] = None,
    ) -> Any:
        url = self._url(path, query)
        payload = None
        if body is not None:
            payload = json.dumps({k: v for k, v in body.items() if v is not None}).encode()
        redirected = False
        attempt = 0
        while True:
            try:
                status, headers, raw = self._attempt(method, url, payload)
            except APIConnectionError:
                if attempt < self.max_retries:
                    time.sleep(_backoff(attempt))
                    attempt += 1
                    continue
                raise
            if status == 308 and not redirected:
                location = headers.get("location")
                if location:
                    target = urllib.parse.urljoin(self.base_url + "/", location)
                    if urllib.parse.urlsplit(target)[:2] == urllib.parse.urlsplit(self.base_url)[:2]:
                        url = target
                        redirected = True
                        continue
            if 200 <= status < 300:
                try:
                    return json.loads(raw)
                except ValueError:
                    raise APIError(status, None, headers, "The API sent a response that is not valid JSON.") from None
            try:
                parsed = json.loads(raw) if raw else None
            except ValueError:
                parsed = None
            error = error_from_response(status, parsed if isinstance(parsed, dict) else None, headers)
            if _should_retry(error) and attempt < self.max_retries:
                wait = _retry_after(headers)
                if wait is not None and wait > RETRY_AFTER_CAP_SECONDS:
                    raise error
                time.sleep(wait if wait is not None else _backoff(attempt))
                attempt += 1
                continue
            raise error
