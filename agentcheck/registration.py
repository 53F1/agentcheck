"""Archivo de registro del agente (registration-v1 de ERC-8004): crear y validar."""

from __future__ import annotations

import re
from typing import Any

from .config import Settings

TYPE = "https://eips.ethereum.org/EIPS/eip-8004#registration-v1"
# namespace:cadena:contrato. Las redes que no son EVM (Solana...) siguen el formato general CAIP-10.
REGISTRY_RE = re.compile(
    r"eip155:[1-9][0-9]*:0x[0-9a-fA-F]{40}"
    r"|(?!eip155:)[-a-z0-9]{3,8}:[-_a-zA-Z0-9]{1,32}:[-.%a-zA-Z0-9]{1,128}"
)
VERSIONED = ("MCP", "A2A", "OASF")  # protocolos para los que el estándar recomienda indicar version


def build(settings: Settings) -> dict[str, Any]:
    url = settings.public_url
    registrations = []
    if settings.agent_id is not None:
        registrations.append({"agentId": settings.agent_id, "agentRegistry": settings.agent_registry})
    return {
        "type": TYPE,
        "name": "AgentCheck",
        "description": (
            "Checks whether an HTTP(S) endpoint is working: DNS, TCP, TLS certificate, HTTP status "
            "and latency. POST /v1/check with {\"url\": \"https://...\"} returns a JSON report "
            "with a score from 0 to 100."
        ),
        "image": f"{url}/logo.svg",
        "services": [
            {"name": "web", "endpoint": f"{url}/"},
            {"name": "OpenAPI", "endpoint": f"{url}/openapi.json", "version": "3.1.0"},
        ],
        "x402Support": settings.x402_enabled,
        "active": True,
        "registrations": registrations,
        "supportedTrust": ["reputation"],
    }


def validate(doc: Any) -> dict[str, list[str]]:
    """Errores = incumple la estructura del estándar. Avisos = recomendaciones."""
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(doc, dict):
        return {"errors": ["El documento debe ser un objeto JSON"], "warnings": []}
    if doc.get("type") != TYPE:
        errors.append(f"type debe ser {TYPE}")
    for key in ("name", "description", "image"):
        if not isinstance(doc.get(key), str) or not doc[key].strip():
            errors.append(f"{key} debe ser un texto no vacío")
    for key in ("x402Support", "active"):
        if not isinstance(doc.get(key), bool):
            errors.append(f"{key} debe ser true o false")

    services = doc.get("services")
    if not isinstance(services, list):
        errors.append("services debe ser una lista")
        if "endpoints" in doc:
            warnings.append("El campo endpoints es de un borrador antiguo: ahora se llama services")
    else:
        if not services:
            warnings.append("services está vacío: nadie sabrá cómo usar el agente")
        for i, item in enumerate(services):
            if not isinstance(item, dict) or not all(
                isinstance(item.get(k), str) and item[k] for k in ("name", "endpoint")
            ):
                errors.append(f"services[{i}] necesita name y endpoint")
                continue
            if item["endpoint"].startswith("http://"):
                warnings.append(f"services[{i}] usa http:// sin cifrar")
            if item["name"].upper() in VERSIONED and not item.get("version"):
                warnings.append(f"services[{i}] no indica version: se recomienda en MCP, A2A y OASF")

    registrations = doc.get("registrations")
    if not isinstance(registrations, list):
        errors.append("registrations debe ser una lista")
    else:
        if not registrations:
            warnings.append("registrations está vacío: añade agentId y agentRegistry tras registrarte")
        for i, item in enumerate(registrations):
            ok = (
                isinstance(item, dict)
                and type(item.get("agentId")) is int
                and item["agentId"] >= 0
                and isinstance(item.get("agentRegistry"), str)
                and REGISTRY_RE.fullmatch(item["agentRegistry"])
            )
            if not ok:
                errors.append(f"registrations[{i}] necesita agentId y agentRegistry (red:cadena:contrato, por ejemplo eip155:1:0x...)")

    trust = doc.get("supportedTrust", [])
    if not isinstance(trust, list) or not all(isinstance(t, str) for t in trust):
        errors.append("supportedTrust debe ser una lista de textos")
    elif not trust:
        warnings.append("Sin supportedTrust el agente solo se usa para descubrimiento")
    return {"errors": errors, "warnings": warnings}
