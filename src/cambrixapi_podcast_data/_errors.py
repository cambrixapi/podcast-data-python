from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional


class PodcastDataAPIError(Exception):
    pass


class APIError(PodcastDataAPIError):
    status: int
    code: Optional[str]
    message: str
    param: Optional[str]
    candidates: Optional[List[Dict[str, Any]]]
    headers: Mapping[str, str]

    def __init__(
        self,
        status: int,
        body: Optional[Dict[str, Any]],
        headers: Mapping[str, str],
        message: Optional[str] = None,
    ) -> None:
        error = body.get("error") if isinstance(body, dict) else None
        error = error if isinstance(error, dict) else {}
        self.status = status
        self.code = error.get("code")
        self.message = message or error.get("message") or f"HTTP {status}"
        self.param = error.get("param")
        self.candidates = error.get("candidates")
        self.headers = headers
        super().__init__(self.message)


class BadRequestError(APIError):
    pass


class AuthenticationError(APIError):
    pass


class PermissionDeniedError(APIError):
    pass


class NotFoundError(APIError):
    pass


class ConflictError(APIError):
    pass


class RateLimitError(APIError):
    pass


class InternalServerError(APIError):
    pass


class APIConnectionError(PodcastDataAPIError):
    def __init__(self, message: str = "Could not connect to PodcastDataAPI.") -> None:
        super().__init__(message)


class APITimeoutError(APIConnectionError):
    def __init__(self) -> None:
        super().__init__("The request timed out.")


_BY_STATUS = {
    400: BadRequestError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    409: ConflictError,
    429: RateLimitError,
}


def error_from_response(status: int, body: Optional[Dict[str, Any]], headers: Mapping[str, str]) -> APIError:
    cls = _BY_STATUS.get(status)
    if cls is None:
        cls = InternalServerError if status >= 500 else APIError
    return cls(status, body, headers)
