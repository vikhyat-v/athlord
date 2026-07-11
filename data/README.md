# data

Non-versioned data lives here (see `.gitignore`); only structure and small seeds are committed.

| Directory | Contents |
| --------- | -------- |
| `samples/` | Small sample clips/sensor fixtures for local development and tests. |
| `seeds/` | Seed data for stores (reference taxonomies, unit tests fixtures). |

Large media, datasets, and model artifacts are stored in object storage and referenced by URI,
never committed to git. The model registry (Phase 5+) tracks model versions used by analyses for
reproducibility.
