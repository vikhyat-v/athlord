"""Inbound adapters: HTTP routers and event consumers that drive use cases."""

from service_template.adapters.inbound.http import build_router

__all__ = ["build_router"]
