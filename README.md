# AI Gateway

A provider-agnostic AI control plane prototype, designed to evolve from model routing into agent governance and secure tool access.

**Status:** Local v0.2 prototype. Providers are simulated; no API keys or paid services required. Agent identity, action authorization and enterprise deployment are planned, not implemented.

## Architecture

```mermaid
flowchart TD
    UI[Web dashboard] --> API[Python HTTP API]
    APP[Client applications] --> API
    API --> ROUTER[Routing and fallback]
    ROUTER --> PROVIDERS[Mock provider adapters]
    ROUTER --> STORE[(SQLite request metadata)]
    STORE --> API
```

## Quick start

Python 3.11 or later is required. No third-party dependencies.

```bash
python3 -m ai_gateway.server
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). Choose **Playground**, submit a prompt, and optionally simulate a provider outage to inspect the fallback trace.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /health | Local service health |
| GET | /api/providers | Available simulated adapters |
| POST | /api/generate | Route a prompt and return its execution trace |
| GET | /api/metrics | Aggregate request statistics |
| GET | /api/history | Latest 100 request records |

Example:

```bash
curl -X POST http://127.0.0.1:8765/api/generate \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Summarize an incident","task":"analysis","provider":"auto","simulate_failure":true}'
```

## Development and testing

```bash
python3 -m unittest discover -s tests -v
```

VS Code tasks are included for starting the server and running tests. GitHub Actions is configured to run the test suite on pushes to main and pull requests across Python 3.11–3.13.

See [development workflow](CONTRIBUTING.md) and [architecture notes](docs/architecture.md).

## Roadmap

- [x] Local gateway API, mock adapters, routing and fallback
- [x] Dashboard, SQLite request history and automated tests
- [ ] Real provider adapters, timeout handling and accurate usage
- [ ] Agent registration, identity and permissions
- [ ] Auditable tool access and policy enforcement
- [ ] Multi-agent orchestration
- [ ] Containers, Kubernetes deployment and production observability

## Limitations

The server listens only on loopback; it is not production-ready. No external provider calls are made. Token counts are rough word-based estimates and latency measures local simulation only. Prompt text is not stored; request metadata is recorded locally. The gateway does not yet authenticate agents or intercept external tool requests. Do not expose this unauthenticated prototype publicly.
