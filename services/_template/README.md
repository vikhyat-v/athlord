# service-template

Reference Athlord microservice. **Copy this to start a new bounded context** (or run
`make scaffold NAME=<name>`). It is a small but complete, runnable example of the mandated
architecture.

## What it demonstrates

- **Clean Architecture layering** with dependencies pointing inward:
  - `domain/` — pure value objects (`ServiceStatus`), zero framework imports.
  - `application/` — use cases (`GetStatusUseCase`) and ports (`Clock`).
  - `adapters/inbound/` — FastAPI router; `adapters/outbound/` — port implementations.
  - `infrastructure/` — `Settings` (12-factor) and the DI `Container`.
  - `main.py` — the composition root (`create_app`).
- **Dependency Injection** via the container; the domain/application never import FastAPI.
- **Structured logging** through `athlord-observability`.
- **Tests**: unit (fake clock, no I/O) and integration (HTTP via `TestClient`).

## Run locally

```bash
uvicorn service_template.main:app --reload
curl localhost:8000/healthz
```

## Extend for a real context

1. Replace `domain/` with your entities/value objects and invariants.
2. Define the ports your use cases need in `application/ports/`.
3. Implement those ports in `adapters/outbound/` (repos, publishers, clients).
4. Add inbound event consumers in `adapters/inbound/` for the pipeline events you handle
   (import types from `athlord-events`).
5. Wire everything in `infrastructure/container.py` and expose it in `main.py`.
