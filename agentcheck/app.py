"""API HTTP del agente. Arranque: uvicorn agentcheck.app:create_app --factory"""

from __future__ import annotations

import html
import ipaddress
import threading
import time
from typing import Any

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field

from . import __version__, registration
from .checker import InvalidTarget, check
from .config import Settings, load_settings

MAX_BODY = 64 * 1024
MAX_CONCURRENT_CHECKS = 10
LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" '
    'fill="#123c38"/><path d="M16 33l11 11 22-24" fill="none" stroke="#fff" stroke-width="6" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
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
    app = FastAPI(title="AgentCheck", version=__version__)
    slots = threading.BoundedSemaphore(MAX_CONCURRENT_CHECKS)
    limiter = RateLimiter(settings.rate_limit_per_minute)

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home() -> str:
        price = f"{settings.price} por informe (x402)" if settings.x402_enabled else "Gratis en esta demo"
        return (
            '<!doctype html><html lang="es"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width"><title>AgentCheck</title>'
            "<style>body{font:16px/1.6 system-ui;max-width:42rem;margin:3rem auto;padding:0 1rem}"
            "pre{background:#f0f3f2;padding:1rem;overflow:auto}</style>"
            "<h1>AgentCheck</h1><p>Diagnóstico de endpoints para agentes y APIs: DNS, TCP, TLS, HTTP y "
            f"latencia, con una nota de 0 a 100.</p><p><strong>{html.escape(price)}</strong></p>"
            '<pre>POST /v1/check\n{"url": "https://example.com/"}</pre>'
            '<p><a href="/docs">Probar la API</a> · '
            '<a href="/agent-registration.json">Registro ERC-8004</a></p></html>'
        )

    @app.get("/logo.svg", include_in_schema=False)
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
    def validate_registration(document: Any = Body()) -> dict[str, Any]:
        """Gratis: revisa un archivo de registro ERC-8004."""
        result = registration.validate(document)
        return {"valid": not result["errors"], **result}

    @app.post("/v1/check")
    def run_check(body: CheckRequest) -> dict[str, Any]:
        """De pago si x402 está activo. Los errores 4xx/5xx no se cobran."""
        if not slots.acquire(blocking=False):
            raise HTTPException(503, "Servicio ocupado; inténtalo en unos segundos")
        try:
            return check(body.url, settings.allow_private_targets)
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
                return JSONResponse({"detail": "Demasiadas peticiones"}, 429, {"Retry-After": "60"})
            length = request.headers.get("content-length", "")
            if not length.isdigit():
                return JSONResponse({"detail": "Falta Content-Length"}, 411)
            if int(length) > MAX_BODY:
                return JSONResponse({"detail": "Petición demasiado grande"}, 413)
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
