"""Generate per-service scaffolding (README, pyproject, package skeleton) from the catalog.

Idempotent: safe to re-run. It writes a `README.md` and `pyproject.toml` for every service in
`service_catalog.CATALOG`, plus a minimal package `__init__.py` per Clean Architecture layer so
the tree is importable. It never overwrites hand-written source beyond these scaffold files.

Usage:
    python scripts/generate_services.py
"""

from __future__ import annotations

from pathlib import Path

from service_catalog import CATALOG, ServiceSpec

ROOT = Path(__file__).resolve().parent.parent
SERVICES = ROOT / "services"


def _pkg(name: str) -> str:
    return name.replace("-", "_")


def _bullet_block(title: str, items: list[str]) -> str:
    if not items:
        return ""
    lines = "\n".join(f"- `{i}`" for i in items)
    return f"\n### {title}\n\n{lines}\n"


def render_readme(spec: ServiceSpec) -> str:
    """Render a service README from its specification."""

    studies = ""
    if spec.studies:
        studies = "\n## Scientific Scope\n\nThis context studies:\n\n" + "\n".join(
            f"- {s}" for s in spec.studies
        ) + "\n"
    stores = ("\n**Data stores:** " + ", ".join(spec.stores) + "\n") if spec.stores else ""

    return f"""# {spec.name}

**Layer:** {spec.layer}

{spec.purpose}
{stores}
## Pipeline Contract
{_bullet_block("Consumes (events)", spec.consumes)}{_bullet_block("Emits (events)", spec.emits)}
Event schemas are defined in `libs/athlord-events`. See the full catalog in
[`../../docs/architecture/03-pipeline.md`](../../docs/architecture/03-pipeline.md).
{studies}
## Architecture

Follows the standard Clean Architecture skeleton (see the `_template` service and
[`../../docs/architecture/01-principles.md`](../../docs/architecture/01-principles.md)):
`domain/` (pure), `application/` (use cases + ports), `adapters/` (inbound/outbound),
`infrastructure/` (config + DI container), `main.py` (composition root).

> Scaffolded in Phase 2. Business logic is implemented in the phase that owns this context
> (see the roadmap in the root `README.md`).
"""


def render_pyproject(spec: ServiceSpec) -> str:
    """Render a service pyproject.toml from its specification."""

    pkg = _pkg(spec.name)
    return f"""[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "{spec.name}"
version = "0.1.0"
description = "Athlord {spec.layer} service: {spec.name}."
requires-python = ">=3.12"
dependencies = [
  "fastapi>=0.111",
  "uvicorn[standard]>=0.30",
  "pydantic>=2.7,<3",
  "pydantic-settings>=2.3",
  "athlord-events",
  "athlord-contracts",
  "athlord-observability",
]

[project.optional-dependencies]
dev = ["pytest>=8", "httpx>=0.27", "mypy>=1.10", "ruff>=0.5"]

[tool.hatch.build.targets.wheel]
packages = ["src/{pkg}"]

[tool.uv.sources]
athlord-events = {{ path = "../../libs/athlord-events", editable = true }}
athlord-contracts = {{ path = "../../libs/athlord-contracts", editable = true }}
athlord-observability = {{ path = "../../libs/athlord-observability", editable = true }}
"""


LAYER_INITS = {
    "domain": '"""Domain layer: pure business types (no framework/I-O imports)."""\n',
    "application": '"""Application layer: use cases and the ports they depend on."""\n',
    "application/ports": '"""Ports: abstract interfaces implemented by outbound adapters."""\n',
    "adapters": '"""Adapters: inbound (drivers) and outbound (driven) implementations."""\n',
    "adapters/inbound": '"""Inbound adapters: API routers and event consumers."""\n',
    "adapters/outbound": '"""Outbound adapters: repositories and external clients."""\n',
    "infrastructure": '"""Infrastructure: configuration and the DI container."""\n',
}


def write_service(spec: ServiceSpec) -> None:
    """Write scaffold files for one service (idempotent)."""

    root = SERVICES / spec.name
    pkg = _pkg(spec.name)
    src = root / "src" / pkg

    (root / "README.md").write_text(render_readme(spec), encoding="utf-8")
    (root / "pyproject.toml").write_text(render_pyproject(spec), encoding="utf-8")

    module_doc = f'"""{spec.name} service ({spec.layer}).\n\n{spec.purpose}\n"""\n\n__version__ = "0.1.0"\n'
    (src / "__init__.py").write_text(module_doc, encoding="utf-8")
    for layer, doc in LAYER_INITS.items():
        (src / layer / "__init__.py").write_text(doc, encoding="utf-8")


def main() -> None:
    for spec in CATALOG:
        write_service(spec)
    print(f"Generated scaffolding for {len(CATALOG)} services.")


if __name__ == "__main__":
    main()
