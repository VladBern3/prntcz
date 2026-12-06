"""CSRF protection for cookie-authenticated mutations.

Browsers always send `Origin` on cross-site POST/PATCH/DELETE. If it is present and not
allow-listed, the request is rejected. Requests without `Origin` (curl, server-to-server) carry
no ambient browser cookies by accident, so they are allowed. Combined with SameSite=Lax cookies.
"""

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class OriginCheckMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, allowed_origins: list[str]) -> None:
        super().__init__(app)
        self.allowed = frozenset(o.rstrip("/") for o in allowed_origins)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        origin = request.headers.get("origin")
        if request.method not in SAFE_METHODS and origin is not None:
            if origin.rstrip("/") not in self.allowed:
                return JSONResponse({"detail": "Origin not allowed"}, status_code=403)
        return await call_next(request)
