"""Unit tests for structured logging helpers."""

import json
import logging

import pytest
from athlord_observability import configure_logging, get_logger


def test_logging_emits_json_with_context(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("test-service", level=logging.INFO)
    log = get_logger("test", analysis_id="abc-123")
    log.info("hello")

    lines = [line for line in capsys.readouterr().out.strip().splitlines() if line]
    record = json.loads(lines[-1])
    assert record["message"] == "hello"
    assert record["analysis_id"] == "abc-123"
    assert record["level"] == "INFO"
