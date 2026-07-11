# CI/CD

Pipelines are defined as GitHub Actions in [`../../.github/workflows/`](../../.github/workflows/).

Stages:

1. **Lint & format** — `ruff`, `black --check`.
2. **Type-check** — `mypy --strict` on `libs/`.
3. **Test** — `pytest` for libraries (and services as they gain logic).
4. **Build** — Docker images per changed service (path-filtered matrix).
5. **Scan** — image vulnerability + dependency audit.
6. **Deploy** — Helm release to the target environment (Phase 10).

This directory holds reusable pipeline fragments and environment-specific deploy configuration
that the workflows reference.
