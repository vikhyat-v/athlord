# infra

Infrastructure-as-code and operations for Athlord.

| Directory | Contents |
| --------- | -------- |
| `docker/` | Shared base images and common Dockerfile fragments. |
| `k8s/` | Helm charts / manifests. Separate CPU (stateless) and GPU (ML worker) node pools; HPA per deployment; stateful sets for data stores. See [`../docs/diagrams/deployment.mmd`](../docs/diagrams/deployment.mmd). |
| `ci/` | CI/CD pipeline definitions (also mirrored under `.github/workflows/`). |
| `observability/` | OpenTelemetry Collector, Prometheus, Grafana dashboards, Loki config. |

Local development uses the root [`docker-compose.yml`](../docker-compose.yml) for data stores.
Production topology is defined here and provisioned via Terraform/Helm (added in Phase 10).
