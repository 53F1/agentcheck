"""Diagnóstico de un endpoint HTTP(S): DNS, TCP, TLS, respuesta y latencia.

El servicio visita URLs que elige el cliente, así que el riesgo principal es SSRF:
que lo usen para llegar a redes internas. Por eso se resuelve el nombre una sola vez,
se rechaza toda IP no pública y se conecta a esa misma IP (sin volver a resolver).
No se siguen redirecciones.
"""

from __future__ import annotations

import http.client
import ipaddress
import json
import socket
import ssl
import threading
import time
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlsplit

from eth_utils import keccak

from .english import message

CONNECT_TIMEOUT = 5.0
TOTAL_TIMEOUT = 10.0
NAT64 = ipaddress.ip_network("64:ff9b::/96")


class InvalidTarget(ValueError):
    """La URL no se puede o no se debe analizar (no se cobra)."""


def is_public(ip_text: str) -> bool:
    ip = ipaddress.ip_address(ip_text)
    if isinstance(ip, ipaddress.IPv6Address):
        # Formatos que esconden una IPv4 dentro de una IPv6.
        if ip.ipv4_mapped or ip.sixtofour or ip.teredo or ip in NAT64:
            return False
    return ip.is_global and not ip.is_multicast


def parse_target(url: str, allow_private: bool = False) -> tuple[str, str, int, str]:
    if len(url) > 2048 or any(ord(c) <= 32 or ord(c) == 127 for c in url):
        raise InvalidTarget("URL demasiado larga o con espacios o caracteres de control")
    try:
        parts = urlsplit(url)
        port = parts.port
        host = (parts.hostname or "").encode("idna").decode("ascii")
    except (ValueError, UnicodeError) as exc:
        raise InvalidTarget("URL mal formada") from exc
    if parts.scheme not in ("http", "https") or not host:
        raise InvalidTarget("Solo se admiten URLs http:// o https://")
    if parts.username is not None or parts.password is not None:
        raise InvalidTarget("No incluyas credenciales en la URL")
    default = 443 if parts.scheme == "https" else 80
    port = default if port is None else port
    if port not in (80, 443) and not allow_private:
        raise InvalidTarget("Solo se admiten los puertos 80 y 443")
    path = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    if not path.isascii():
        raise InvalidTarget("Codifica en porcentaje los caracteres no ASCII de la ruta")
    return parts.scheme, host, port, path


def score(report: dict[str, Any]) -> int:
    """Nota 0-100 con reglas fijas, para que un validador pueda repetirla."""
    if not report["reachable"]:
        return 0
    points = 40
    status = report["http_status"]
    if status is not None:
        points += 30 if status < 400 else 10 if status < 500 else 0
        points += 10 if report["total_ms"] < 1000 else 5 if report["total_ms"] < 3000 else 0
    if report["tls"] and report["tls"]["valid"]:
        points += 20 if report["tls"]["days_left"] >= 14 else 10
    return points


def check(url: str, allow_private: bool = False, english: bool = False) -> dict[str, Any]:
    scheme, host, port, path = parse_target(url, allow_private)
    started = time.perf_counter()

    def elapsed() -> float:
        return round((time.perf_counter() - started) * 1000, 1)

    report: dict[str, Any] = {
        "url": url,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "reachable": False,
        "ip": None,
        "dns_ms": None,
        "tcp_ms": None,
        "tls": None,
        "http_status": None,
        "total_ms": None,
        "error": None,
    }
    sock: socket.socket | None = None
    watchdog: threading.Timer | None = None
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        addresses = list(dict.fromkeys(str(info[4][0]) for info in infos))
        if not allow_private and not all(is_public(a) for a in addresses):
            raise InvalidTarget("El destino apunta a una red privada o reservada")
        report["dns_ms"] = elapsed()
        # Se prefiere IPv4: muchos servidores no tienen salida IPv6.
        report["ip"] = next((a for a in addresses if ":" not in a), addresses[0])

        before = time.perf_counter()
        sock = socket.create_connection((report["ip"], port), timeout=CONNECT_TIMEOUT)
        report["tcp_ms"] = round((time.perf_counter() - before) * 1000, 1)
        report["reachable"] = True

        # El timeout del socket es por lectura; esto corta a quien responda gota a gota.
        # Peor caso: TOTAL_TIMEOUT más una lectura ya bloqueada (CONNECT_TIMEOUT).
        raw = sock

        def abort() -> None:
            try:
                raw.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

        watchdog = threading.Timer(TOTAL_TIMEOUT, abort)
        watchdog.daemon = True
        watchdog.start()

        if scheme == "https":
            try:
                tls_sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            except ssl.SSLCertVerificationError as exc:
                report["tls"] = {"valid": False, "version": None, "expires_at": None, "days_left": None}
                report["error"] = f"Certificado no válido: {exc.verify_message}"
                return finish(report, elapsed(), english)
            sock = tls_sock

            def abort_tls() -> None:
                try:
                    socket.socket.shutdown(tls_sock, socket.SHUT_RDWR)
                except OSError:
                    pass

            # wrap_socket se queda con el descriptor: hay que cortar el socket nuevo.
            watchdog.cancel()
            watchdog = threading.Timer(TOTAL_TIMEOUT, abort_tls)
            watchdog.daemon = True
            watchdog.start()
            expires = ssl.cert_time_to_seconds(str(tls_sock.getpeercert()["notAfter"]))  # type: ignore[index]
            report["tls"] = {
                "valid": True,
                "version": tls_sock.version(),
                "expires_at": datetime.fromtimestamp(expires, timezone.utc).isoformat(),
                "days_left": int((expires - time.time()) // 86400),
            }

        conn = http.client.HTTPConnection(host, port)
        conn.sock = sock
        conn.request("GET", path, headers={"User-Agent": "AgentCheck/0.1", "Connection": "close"})
        report["http_status"] = conn.getresponse().status
    except InvalidTarget:
        raise
    except socket.gaierror:
        report["error"] = "El nombre no resuelve en DNS"
    except TimeoutError:
        report["error"] = "Tiempo de espera agotado"
    except (OSError, http.client.HTTPException, ValueError) as exc:
        report["error"] = f"Fallo de conexión: {type(exc).__name__}"
    finally:
        if watchdog:
            watchdog.cancel()
        if sock:
            sock.close()
    return finish(report, elapsed(), english)


def finish(report: dict[str, Any], total_ms: float, english: bool) -> dict[str, Any]:
    if english and report["error"]:  # antes de la huella, que cubre también este texto
        report["error"] = message(report["error"])
    report["total_ms"] = total_ms
    report["score"] = score(report)
    report["report_hash"] = report_hash(report)
    return report


def report_hash(report: dict[str, Any]) -> str:
    """keccak256 del informe en JSON canónico, sin el propio campo report_hash."""
    body = {k: v for k, v in report.items() if k != "report_hash"}
    data = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return "0x" + keccak(text=data).hex()
