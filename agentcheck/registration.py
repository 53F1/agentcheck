"""Archivo de registro del agente (registration-v1 de ERC-8004): crear y validar."""

from __future__ import annotations

import re
from typing import Any

from .config import Settings

TYPE = "https://eips.ethereum.org/EIPS/eip-8004#registration-v1"
REGISTRY_RE = re.compile(r"^eip155:[1-9]\d*:0x[0-9a-fA-F]{40}$")


def build(settings: Settings) -> dict[str, Any]:
    url = settings.public_url
    registrations = []
    if settings.agent_id is not None:
        registrations.append({"agentId": settings.agent_id, "agentRegistry": settings.agent_registry})
    return {
        "type": TYPE,
        "name": "AgentCheck",
        "description": (
            "Comprueba la disponibilidad de un endpoint HTTP(S): DNS, TCP, certificado TLS, "
            "estado HTTP y latencia. POST /v1/check con {\"url\": \"https://...\"} devuelve un "
            "informe JSON con una nota de 0 a 100."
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
            elif item["endpoint"].startswith("http://"):
                warnings.append(f"services[{i}] usa http:// sin cifrar")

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
                and REGISTRY_RE.match(item["agentRegistry"])
            )
            if not ok:
                errors.append(f"registrations[{i}] necesita agentId y agentRegistry (eip155:cadena:0x...)")

    trust = doc.get("supportedTrust", [])
    if not isinstance(trust, list) or not all(isinstance(t, str) for t in trust):
        errors.append("supportedTrust debe ser una lista de textos")
    elif not trust:
        warnings.append("Sin supportedTrust el agente solo se usa para descubrimiento")
    return {"errors": errors, "warnings": warnings}
