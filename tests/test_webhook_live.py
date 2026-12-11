"""Regression test using an authentic Alertmanager notification."""

import json
from pathlib import Path

from aiops_bot.webhook import parse_payload


def test_recorded_live_alertmanager_payload():

    path = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "alertmanager-live-v4.json"
    )

    payload = json.loads(path.read_text())

    assert payload["version"] == "4"

    assert any(
        alert["status"] == "firing"
        and alert["labels"]["instance"] == "orders-2:8000"
        and alert["labels"]["alertname"] == "OrdersHighErrorRate"
        for alert in payload["alerts"]
    )

    findings = parse_payload(payload)

    assert "orders-2" in findings

    assert any(
        "OrdersHighErrorRate" in reason
        for reason in findings["orders-2"]
    )
