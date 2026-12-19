"""API HTTP del agente. Arranque: uvicorn agentcheck.app:create_app --factory"""

from __future__ import annotations

import ipaddress
import threading
import time
from typing import Any

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import __version__, docs, english, layout, page, registration
from .checker import InvalidTarget, check
from .config import Settings, load_settings

MAX_BODY = 64 * 1024
MAX_CONCURRENT_CHECKS = 10
LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="12" fill="#3f649c"/>'
    '<path fill="#fff" d="M7 32h10v10h-10zM17 42h10v10h-10zM27 32h10v10h-10zM37 22h10v10h-10zM47 12h10v10h-10z"/></svg>'
)


class CheckRequest(BaseModel):
    url: str = Field(max_length=2048, examples=["https://example.com/"])


class RateLimiter:
    """Máximo de peticiones por cliente en cada minuto natural."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self.window = -1
        self.counts: dict[str, int] = {}

    def allow(self, client: str) -> bool:
        if self.per_minute == 0:
            return True
        window = int(time.monotonic() // 60)
        if window != self.window:  # vaciar cada minuto también limita la memoria
            self.window, self.counts = window, {}
        try:
            ip = ipaddress.ip_address(client)
            if ip.version == 6:  # un solo cliente suele controlar todo un /64
                client = str(ipaddress.ip_network((ip, 64), strict=False))
        except ValueError:
            pass
        self.counts[client] = self.counts.get(client, 0) + 1
        return self.counts[client] <= self.per_minute


def create_app(settings: Settings | None = None, facilitator: Any = None) -> FastAPI:
    settings = settings or load_settings()
    app = FastAPI(title="AgentCheck", version=__version__, docs_url=None, redoc_url=None)  # /docs es propia
    slots = threading.BoundedSemaphore(MAX_CONCURRENT_CHECKS)
    limiter = RateLimiter(settings.rate_limit_per_minute)
    pages = {
        path: {"es": render(settings, LOGO), "en": render(settings, LOGO, english=True)}
        for path, render in (
            ("/", page.render), ("/docs", docs.render), ("/privacy", layout.privacy),
            ("/support", layout.support), ("404", layout.missing),
        )
    }

    images = {"/card.png": layout.card(), "/apple-touch-icon.png": layout.icon()}

    def wants_english(request: Request) -> bool:
        return english.api_in_english(request.headers.get("accept-language", ""))

    def say(request: Request, text: str) -> str:
        return english.message(text) if wants_english(request) else text

    def show(request: Request, name: str, lang: str = "", status: int = 200) -> HTMLResponse:
        if lang not in ("es", "en"):
            lang = "en" if english.prefers_english(request.headers.get("accept-language", "")) else "es"
        return HTMLResponse(pages[name][lang], status, {"Vary": "Accept-Language", "Content-Language": lang})

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> Response:
        if exc.status_code == 404 and "text/html" in request.headers.get("accept", ""):
            return show(request, "404", request.query_params.get("lang", ""), 404)
        detail = {404: "No existe", 405: "Método no permitido"}.get(exc.status_code, exc.detail)
        return JSONResponse({"detail": say(request, detail)}, exc.status_code, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def invalid_body(request: Request, exc: RequestValidationError) -> Response:
        errors = jsonable_encoder(exc.errors())
        if not wants_english(request):
            for error in errors:
                error["msg"] = english.INVALID_BODY.get(error["type"], error["msg"])
        return JSONResponse({"detail": errors}, 422)

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    @app.get("/docs", response_class=HTMLResponse, include_in_schema=False)
    @app.get("/privacy", response_class=HTMLResponse, include_in_schema=False)
    @app.get("/support", response_class=HTMLResponse, include_in_schema=False)
    def html_page(request: Request, lang: str = "") -> HTMLResponse:
        return show(request, request.scope["route"].path, lang)

    @app.get("/card.png", include_in_schema=False)
    @app.get("/apple-touch-icon.png", include_in_schema=False)
    def image(request: Request) -> Response:
        return Response(images[request.scope["route"].path], media_type="image/png")

    @app.get("/robots.txt", include_in_schema=False)
    def robots() -> Response:
        return Response(f"User-agent: *\nAllow: /\nSitemap: {settings.public_url}/sitemap.xml\n", media_type="text/plain")

    @app.get("/sitemap.xml", include_in_schema=False)
    def sitemap() -> Response:
        return Response(layout.sitemap(settings), media_type="application/xml")

    @app.get("/logo.svg", include_in_schema=False)
    @app.get("/favicon.ico", include_in_schema=False)
    def logo() -> Response:
        return Response(LOGO, media_type="image/svg+xml")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    # La segunda ruta demuestra que este dominio pertenece al agente registrado.
    @app.get("/agent-registration.json")
    @app.get("/.well-known/agent-registration.json", include_in_schema=False)
    def agent_registration() -> dict[str, Any]:
        return registration.build(settings)

    @app.post("/v1/validate-registration")
    def validate_registration(request: Request, document: Any = Body()) -> dict[str, Any]:
        """Free: checks an ERC-8004 registration file."""
        result = {kind: [say(request, text) for text in texts] for kind, texts in registration.validate(document).items()}
        return {"valid": not result["errors"], **result}

    @app.post("/v1/check")
    def run_check(request: Request, body: CheckRequest) -> dict[str, Any]:
        """Inspects an address. Paid if x402 is enabled; 4xx/5xx errors are never charged."""
        if not slots.acquire(blocking=False):
            raise HTTPException(503, "Servicio ocupado; inténtalo en unos segundos")
        try:
            return check(body.url, settings.allow_private_targets, wants_english(request))
        except InvalidTarget as exc:
            raise HTTPException(400, str(exc)) from exc
        finally:
            slots.release()

    if settings.x402_enabled:
        _add_payments(app, settings, facilitator)

    # Se añade el último para que actúe el primero, antes del cobro.
    @app.middleware("http")
    async def limit_body(request: Request, call_next: Any) -> Response:
        if request.method == "POST":
            client = request.headers.get(settings.client_ip_header, "") if settings.client_ip_header else ""
            client = client or (request.client.host if request.client else "")
            if not limiter.allow(client):
                return JSONResponse({"detail": say(request, "Demasiadas peticiones")}, 429, {"Retry-After": "60"})
            length = request.headers.get("content-length", "")
            if not length.isdigit():
                return JSONResponse({"detail": say(request, "Falta Content-Length")}, 411)
            if int(length) > MAX_BODY:
                return JSONResponse({"detail": say(request, "Petición demasiado grande")}, 413)
        return await call_next(request)

    return app


def _add_payments(app: FastAPI, settings: Settings, facilitator: Any) -> None:
    from x402.http import FacilitatorConfig, HTTPFacilitatorClient, PaymentOption
    from x402.http.middleware.fastapi import PaymentMiddlewareASGI
    from x402.http.types import RouteConfig
    from x402.mechanisms.evm.exact import ExactEvmServerScheme
    from x402.server import x402ResourceServer

    client = facilitator or HTTPFacilitatorClient(FacilitatorConfig(url=settings.facilitator_url))
    server = x402ResourceServer(client)
    server.register(settings.caip2, ExactEvmServerScheme())
    option = PaymentOption(
        scheme="exact", pay_to=settings.pay_to, price=settings.price, network=settings.caip2
    )
    routes = {
        "POST /v1/check": RouteConfig(
            accepts=[option], mime_type="application/json", description="Diagnóstico de un endpoint"
        )
    }
    app.add_middleware(PaymentMiddlewareASGI, routes=routes, server=server)
