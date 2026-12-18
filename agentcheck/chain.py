"""Acceso a los registros ERC-8004."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from web3 import Web3

from .config import ROOT

ABIS = ROOT / "vendor" / "erc-8004" / "abis"


@dataclass(frozen=True)
class Network:
    chain_id: int
    rpc: str
    identity: str
    reputation: str
    explorer: str
    testnet: bool


# Direcciones del README oficial (commit b9e466c). El Validation Registry no tiene
# dirección oficial publicada, por eso no aparece aquí.
NETWORKS = {
    "sepolia": Network(
        11155111, "https://ethereum-sepolia-rpc.publicnode.com",
        "0x8004A818BFB912233c491871b3d84c89A494BD9e", "0x8004B663056A597Dffe9eCcC1965A193B7388713",
        "https://sepolia.etherscan.io", True,
    ),
    "base-sepolia": Network(
        84532, "https://sepolia.base.org",
        "0x8004A818BFB912233c491871b3d84c89A494BD9e", "0x8004B663056A597Dffe9eCcC1965A193B7388713",
        "https://sepolia.basescan.org", True,
    ),
    "base": Network(
        8453, "https://mainnet.base.org",
        "0x8004A169FB4a3325136EB29fA0ceB6D2e539a432", "0x8004BAa17C55a88189AE136b182e5fdA19dE9b63",
        "https://basescan.org", False,
    ),
}


def abi(name: str) -> list[dict[str, Any]]:
    data = json.loads((ABIS / f"{name}.json").read_text(encoding="utf-8"))
    return data["abi"] if isinstance(data, dict) else data


def connect(name: str, rpc: str | None = None) -> tuple[Web3, Network]:
    network = NETWORKS[name]
    w3 = Web3(Web3.HTTPProvider(rpc or network.rpc, request_kwargs={"timeout": 20}))
    if w3.eth.chain_id != network.chain_id:
        raise RuntimeError(f"El RPC no corresponde a {name} (cadena {network.chain_id})")
    return w3, network


def registry_id(chain_id: int, identity: str) -> str:
    return f"eip155:{chain_id}:{identity}"
