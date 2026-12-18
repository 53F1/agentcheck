# AgentCheck

Agente que analiza endpoints HTTP(S) (DNS, TCP, certificado TLS, estado y latencia) y devuelve una nota de 0 a 100.
Usa [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004) para su identidad y admite cobro por petición con x402.

Versión de prueba: solo redes de testnet.

```
POST /v1/check                  {"url": "https://example.com/"}
POST /v1/validate-registration  revisa un archivo de registro ERC-8004
GET  /agent-registration.json   registro de este agente
```

## Ejecutarlo

```
pip install -r requirements.txt -c deploy/constraints.txt
uvicorn agentcheck.app:create_app --factory
```

La configuración se hace con variables de entorno; están explicadas en `.env.example`. Este repositorio no contiene
ni necesita claves privadas.
