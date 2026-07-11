"""Composition root: build configuration, the DI container, and the FastAPI app.

This is the entrypoint that wires everything together and is referenced by the Dockerfile's
``uvicorn`` command. Keep it thin: it only assembles and starts; logic lives in the layers.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI

from athlord_observability import configure_logging
from service_template.adapters.inbound import build_router
from service_template.infrastructure.config import Settings
from service_template.infrastructure.container import Container


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        A fully wired :class:`fastapi.FastAPI` instance.
    """

    settings = Settings()
    configure_logging(settings.service_name, level=logging.getLevelName(settings.log_level))

    container = Container(settings)
    app = FastAPI(title=settings.service_name, version=settings.version)
    app.include_router(build_router(container.get_status_use_case))
    return app


app = create_app()
