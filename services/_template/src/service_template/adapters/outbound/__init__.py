"""Outbound adapters: concrete implementations of application ports."""

from service_template.adapters.outbound.system_clock import SystemClock

__all__ = ["SystemClock"]
