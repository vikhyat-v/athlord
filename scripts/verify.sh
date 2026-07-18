#!/usr/bin/env bash
# Verify Athlord Phase 1–3: unit tests + database migrations + Qdrant bootstrap.
# Safe to run repeatedly. Uses alternate ports when 5432/5433 are occupied.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PG_PORT="${ATHLORD_TEST_PG_PORT:-55432}"
TS_PORT="${ATHLORD_TEST_TS_PORT:-55433}"
QDRANT_URL="${QDRANT_URL:-http://localhost:6333}"

PG_CONTAINER="${ATHLORD_TEST_PG_CONTAINER:-athlord-verify-pg}"
TS_CONTAINER="${ATHLORD_TEST_TS_CONTAINER:-athlord-verify-ts}"

echo "==> Athlord verification"
echo "    project: $ROOT"

if [[ ! -d .venv ]]; then
  echo "==> Creating virtualenv..."
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Installing editable packages..."
python -m pip install -q --upgrade pip
python -m pip install -q -e libs/athlord-persistence \
  -e libs/athlord-science-kernel \
  -e libs/athlord-contracts \
  -e libs/athlord-events \
  -e libs/athlord-observability \
  -e services/_template \
  -e services/identity \
  -e services/registry \
  -e services/orchestrator \
  -e services/sensor-ingest \
  -e services/physics-engine \
  -e services/biomechanics-engine \
  -e services/rag-evidence

echo "==> Unit + integration tests (pytest)..."
python -m pytest -q --tb=line
echo "    pytest: OK"

echo "==> Type-check shared libraries (mypy)..."
python -m pip install -q mypy
mypy libs
echo "    mypy: OK"

if ! command -v docker >/dev/null 2>&1; then
  echo "==> Docker not found — skipping live database checks."
  echo "DONE (tests only)."
  exit 0
fi

echo "==> Starting test Postgres on port $PG_PORT..."
docker rm -f "$PG_CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$PG_CONTAINER" \
  -e POSTGRES_USER=athlord \
  -e POSTGRES_PASSWORD=athlord \
  -e POSTGRES_DB=athlord \
  -p "${PG_PORT}:5432" \
  postgres:16 >/dev/null

echo "==> Starting test TimescaleDB on port $TS_PORT..."
docker rm -f "$TS_CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$TS_CONTAINER" \
  -e POSTGRES_USER=athlord \
  -e POSTGRES_PASSWORD=athlord \
  -e POSTGRES_DB=athlord_ts \
  -p "${TS_PORT}:5432" \
  timescale/timescaledb:latest-pg16 >/dev/null

wait_pg() {
  local container=$1
  local i
  for i in $(seq 1 40); do
    if docker exec "$container" pg_isready -U athlord >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  echo "ERROR: $container did not become ready in time." >&2
  return 1
}

wait_pg "$PG_CONTAINER"
wait_pg "$TS_CONTAINER"
echo "    databases: ready"

export POSTGRES_HOST=localhost
export POSTGRES_PORT="$PG_PORT"
export POSTGRES_USER=athlord
export POSTGRES_PASSWORD=athlord
export POSTGRES_DB=athlord

echo "==> PostgreSQL migrations (identity, registry, orchestrator, rag-evidence)..."
for svc in identity registry orchestrator rag-evidence; do
  echo "    upgrading $svc..."
  (cd "services/$svc" && PYTHONPATH=src alembic upgrade head)
done

TABLE_COUNT=$(docker exec "$PG_CONTAINER" psql -U athlord -d athlord -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('identity','registry','medical','orchestrator','rag');")
echo "    relational tables: $TABLE_COUNT"

export TIMESCALE_HOST=localhost
export TIMESCALE_PORT="$TS_PORT"
export TIMESCALE_USER=athlord
export TIMESCALE_PASSWORD=athlord
export TIMESCALE_DB=athlord_ts

echo "==> TimescaleDB migrations (sensor-ingest, physics-engine, biomechanics-engine)..."
for svc in sensor-ingest physics-engine biomechanics-engine; do
  echo "    upgrading $svc..."
  (cd "services/$svc" && PYTHONPATH=src alembic upgrade head)
done

HYPER_COUNT=$(docker exec "$TS_CONTAINER" psql -U athlord -d athlord_ts -tAc \
  "SELECT count(*) FROM timescaledb_information.hypertables;")
echo "    hypertables: $HYPER_COUNT"

echo "==> Qdrant collection bootstrap..."
if curl -sf "${QDRANT_URL}/readyz" >/dev/null 2>&1; then
  QDRANT_URL="$QDRANT_URL" PYTHONPATH=services/rag-evidence/src python - <<'PY'
from qdrant_client import QdrantClient
from rag_evidence.infrastructure.config import QdrantSettings
from rag_evidence.infrastructure.vector import ensure_collection

settings = QdrantSettings(vector_size=8)
client = QdrantClient(url=settings.url)
created = ensure_collection(client, settings)
info = client.get_collection(settings.collection)
print(f"    collection={settings.collection} created={created} vectors={info.config.params.vectors.size}")
PY
else
  echo "    Qdrant not reachable at $QDRANT_URL — start with: COMPOSE_PROJECT_NAME=athlord docker-compose up -d qdrant"
fi

echo "==> Reference service smoke test..."
PYTHONPATH=services/_template/src python - <<'PY'
from fastapi.testclient import TestClient
from service_template.main import app

client = TestClient(app)
r = client.get("/healthz")
assert r.status_code == 200, r.text
print(f"    GET /healthz -> {r.json()}")
PY

echo ""
echo "ALL CHECKS PASSED"
echo "Test Postgres:  localhost:$PG_PORT (container: $PG_CONTAINER)"
echo "Test Timescale: localhost:$TS_PORT (container: $TS_CONTAINER)"
echo "Stop test DBs:   docker rm -f $PG_CONTAINER $TS_CONTAINER"
