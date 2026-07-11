# athlord-observability

Uniform observability for every Athlord service.

- `configure_logging(service)` — structured JSON logs to stdout (Loki/ELK-ready).
- `get_logger(name, **context)` — bind `analysis_id` / `trace_id` to every record for
  correlation across the async pipeline.

OpenTelemetry tracing helpers ship under the optional `otel` extra. Metrics conventions and
Grafana dashboards live in [`../../infra/observability/`](../../infra/observability/).
