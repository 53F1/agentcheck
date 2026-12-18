"""Configuración desde variables de entorno o .env. Aquí nunca va una clave privada."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from eth_utils import is_address

ROOT = Path(__file__).resolve().parent.parent
TESTNET_FACILITATOR = "https://x402.org/facilitator"
CHAINS = {"base-sepolia": 84532, "base": 8453}


@dataclass(frozen=True)
class Settings:
    public_url: str = "http://127.0.0.1:8000"
    agent_id: int | None = None
    agent_registry: str | None = None  # eip155:<cadena>:<contrato>
    allow_private_targets: bool = False
    rate_limit_per_minute: int = 30  # por IP; 0 lo desactiva
    client_ip_header: str = ""  # cabecera con la IP real si hay un proxy que la fija
    x402_enabled: bool = False
    network: str = "base-sepolia"
    pay_to: str = ""
    price: str = "$0.01"
    facilitator_url: str = TESTNET_FACILITATOR

    def __post_init__(self) -> None:
        if self.rate_limit_per_minute < 0:
            raise ValueError("RATE_LIMIT_PER_MINUTE no puede ser negativo")
        if (self.agent_id is None) != (self.agent_registry is None):
            raise ValueError("AGENT_ID y AGENT_REGISTRY van juntos")
        if not self.x402_enabled:
            return
        if self.network not in CHAINS:
            raise ValueError(f"X402_NETWORK debe ser uno de {sorted(CHAINS)}")
        if not is_address(self.pay_to) or int(self.pay_to, 16) == 0:
            raise ValueError("PAY_TO debe ser tu dirección pública de cobro")
        if self.network == "base" and self.facilitator_url.rstrip("/") == TESTNET_FACILITATOR:
            raise ValueError("El facilitador x402.org es solo para testnet")
        if "cdp.coinbase.com" in self.facilitator_url:
            raise ValueError("El facilitador de Coinbase exige autenticación, aún sin implementar (docs/mainnet.md)")

    @property
    def caip2(self) -> str:
        return f"eip155:{CHAINS[self.network]}"


def load_settings() -> Settings:
    load_dotenv(ROOT / ".env")
    env = os.environ
    flag = lambda name: env.get(name, "").strip().lower() in ("1", "true", "yes")  # noqa: E731
    agent_id = env.get("AGENT_ID", "").strip()
    return Settings(
        # Render publica su propia dirección en RENDER_EXTERNAL_URL.
        public_url=(env.get("PUBLIC_URL") or env.get("RENDER_EXTERNAL_URL") or Settings.public_url).rstrip("/"),
        agent_id=int(agent_id) if agent_id else None,  # el 0 es un id válido
        agent_registry=env.get("AGENT_REGISTRY", "").strip() or None,
        allow_private_targets=flag("ALLOW_PRIVATE_TARGETS"),
        rate_limit_per_minute=int(env.get("RATE_LIMIT_PER_MINUTE") or Settings.rate_limit_per_minute),
        # Render está detrás de Cloudflare, que fija esta cabecera y no deja falsificarla.
        client_ip_header=env.get("CLIENT_IP_HEADER") or ("cf-connecting-ip" if flag("RENDER") else ""),
        x402_enabled=flag("X402_ENABLED"),
        network=env.get("X402_NETWORK", Settings.network),
        pay_to=env.get("PAY_TO", "").strip(),
        price=env.get("X402_PRICE", Settings.price),
        facilitator_url=env.get("X402_FACILITATOR_URL", Settings.facilitator_url),
    )
