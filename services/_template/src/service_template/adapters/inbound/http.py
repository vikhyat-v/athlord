"""Inbound HTTP adapter.

Translates HTTP requests into use-case calls and domain results into responses. Framework code
(FastAPI) lives only here, never in the application or domain layers.
"""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from service_template.application.get_status import GetStatusUseCase


class StatusResponse(BaseModel):
    """HTTP representation of the service status."""

    service: str
    version: str
    health: str


def build_router(get_status: GetStatusUseCase) -> APIRouter:
    """Build the service's HTTP router with its use cases injected.

    Args:
        get_status: The status use case to expose.

    Returns:
        A configured :class:`fastapi.APIRouter`.
    """

    router = APIRouter()

    @router.get("/healthz", response_model=StatusResponse, tags=["health"])
    def healthz() -> StatusResponse:
        status = get_status.execute()
        return StatusResponse(
            service=status.service,
            version=status.version,
            health=status.health.value,
        )

    return router
