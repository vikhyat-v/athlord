# Contributing to Athlord

## Ground rules

- Follow the architecture doctrine in [`docs/architecture/01-principles.md`](docs/architecture/01-principles.md).
  Deviations require an ADR in [`docs/adr/`](docs/adr/).
- Production-grade code only: no placeholders, no `TODO` markers, no fake implementations.
- Every module, class, and function is documented (Google-style docstrings).
- Domain and application layers must not import frameworks, ORMs, or drivers.

## Repository shape

Polyglot monorepo. See [`docs/architecture/07-folder-structure.md`](docs/architecture/07-folder-structure.md).
Shared code lives in `libs/`; each bounded context is a service under `services/`.

## Adding a service

1. Add its spec to `scripts/service_catalog.py`, then run `make gen-services`; **or**
2. `make scaffold NAME=<service-name>` to copy the `_template` reference and rename its package.

## Local development

```bash
cp .env.example .env          # fill in secrets
make up                       # start data stores + core services
make test-libs                # run shared library tests
make lint type                # lint + strict type-check
```

## Quality gates (enforced in CI)

- `ruff` (lint) + `black` (format) + `mypy --strict` (types on libs).
- `pytest` unit + integration; contract tests for event schemas; benchmarks for CV/ML stages.
- Conventional Commits; trunk-based development with short-lived branches.

## Commit style

Conventional Commits, e.g. `feat(physics-engine): add ground reaction force estimator`.
