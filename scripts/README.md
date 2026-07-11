# scripts

Developer tooling for the Athlord monorepo.

| Script | Purpose |
| ------ | ------- |
| `service_catalog.py` | Single source of truth for the service map (layer, purpose, events, scientific scope). |
| `generate_services.py` | Generate per-service `README.md`, `pyproject.toml`, and package skeleton from the catalog. Idempotent. |
| `scaffold_service.py` | Create a brand-new service by copying the `_template` reference and renaming its package. |

```bash
python scripts/generate_services.py         # refresh all service scaffolding from the catalog
python scripts/scaffold_service.py agent-x  # create a new service from the template
```
