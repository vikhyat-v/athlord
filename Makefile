# Athlord developer entrypoints.
.DEFAULT_GOAL := help
SHELL := /bin/bash

.PHONY: help
help: ## Show this help.
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

.PHONY: verify
verify: ## Run full verification (pytest + mypy + DB migrations + Qdrant smoke test).
	bash scripts/verify.sh

.PHONY: up
up: ## Start local infrastructure + core services (docker compose).
	COMPOSE_PROJECT_NAME=athlord docker-compose up -d 2>/dev/null || docker compose up -d

.PHONY: down
down: ## Stop local infrastructure.
	COMPOSE_PROJECT_NAME=athlord docker-compose down 2>/dev/null || docker compose down

.PHONY: logs
logs: ## Tail docker compose logs.
	docker compose logs -f

.PHONY: scaffold
scaffold: ## Create a new service from the template: make scaffold NAME=agent-x
	@test -n "$(NAME)" || (echo "Usage: make scaffold NAME=<service-name>" && exit 1)
	python scripts/scaffold_service.py $(NAME)

.PHONY: gen-services
gen-services: ## Regenerate per-service scaffolding from the service catalog.
	python scripts/generate_services.py

.PHONY: lint
lint: ## Lint all Python code.
	ruff check libs services scripts

.PHONY: fmt
fmt: ## Format all Python code.
	ruff check --fix libs services scripts
	black libs services scripts

.PHONY: type
type: ## Type-check the shared libraries (strict).
	mypy libs

.PHONY: test-libs
test-libs: ## Run the shared library test suites.
	python -m pytest libs

.PHONY: test
test: ## Run all Python tests.
	python -m pytest

.PHONY: frontend
frontend: ## Run the dashboard dev server.
	cd frontend && npm run dev
