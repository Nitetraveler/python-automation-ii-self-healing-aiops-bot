import copy
import json

from pathlib import Path
from unittest.mock import Mock

import pytest

from docker.errors import DockerException

from aiops_bot.config import load_config
from aiops_bot.webhook import (
    parse_payload,
    WebhookProcessor,
)

from test_remediate import (
    FakeContainer,
    Clock,
    make,
)


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def payload():

    return json.loads(
        (
            ROOT /
            "tests/fixtures/alertmanager-v4.json"
        ).read_text()
    )


@pytest.fixture
def cfg():

    return load_config(ROOT / "config.yaml")


def test_firing_and_resolved_alerts(payload):

    findings = parse_payload(payload)

    assert set(findings) == {"orders-2"}
    assert len(findings["orders-2"]) == 1

    assert "OrdersHighErrorRate" in (
        findings["orders-2"][0]
    )


def test_duplicate_alerts_deduplicated(payload):

    payload["alerts"].append(
        copy.deepcopy(payload["alerts"][0])
    )

    findings = parse_payload(payload)

    assert set(findings) == {"orders-2"}
    assert len(findings["orders-2"]) == 1


def test_multiple_services_mapped(payload):

    payload["alerts"][1]["status"] = "firing"

    findings = parse_payload(payload)

    assert set(findings) == {
        "orders-2",
        "orders-3",
    }


@pytest.mark.parametrize("invalid", [
    [],
    {"version": "3", "alerts": []},
    {"version": "4", "alerts": "invalid"},
    {"version": "4", "alerts": [123]},
    {
        "version": "4",
        "alerts": [{"status": "firing"}],
    },
    {
        "version": "4",
        "alerts": [
            {"status": "firing", "labels": {}}
        ],
    },
])
def test_invalid_payload_rejected(invalid):

    with pytest.raises(ValueError):
        parse_payload(invalid)


def test_unknown_service_ignored(cfg, payload):

    payload["alerts"][0]["labels"]["instance"] = (
        "unknown-container:8000"
    )

    remediator = Mock()

    processor = WebhookProcessor(
        cfg,
        execute=True,
        remediator=remediator,
    )

    assert processor.process(payload) == []

    remediator.remediate.assert_not_called()


def test_default_dry_run_never_restarts(
    cfg, payload, tmp_path
):

    container = FakeContainer("orders-2")

    remediator = make(
        tmp_path,
        Clock(),
        container,
        dry_run=False,
    )

    processor = WebhookProcessor(
        cfg,
        remediator=remediator,
    )

    actions = processor.process(payload)

    assert len(actions) == 1
    assert actions[0]["action"] == "dry-run"
    assert container.restarts == 0

    assert not (
        tmp_path / "state.json"
    ).exists()


def test_execute_and_cooldown(
    cfg, payload, tmp_path
):

    container = FakeContainer("orders-2")

    clock = Clock()

    remediator = make(
        tmp_path,
        clock,
        container,
    )

    processor = WebhookProcessor(
        cfg,
        execute=True,
        remediator=remediator,
    )

    first = processor.process(payload)

    assert len(first) == 1
    assert first[0]["action"] == "restarted"
    assert container.restarts == 1

    clock.t += 60

    second = processor.process(payload)

    assert second[0]["action"] == "suppressed"
    assert "cooldown" in second[0]["detail"]
    assert container.restarts == 1

    clock.t += 300

    third = processor.process(payload)

    assert third[0]["action"] == "restarted"
    assert container.restarts == 2


def test_hourly_restart_budget(
    cfg, payload, tmp_path
):

    container = FakeContainer("orders-2")

    clock = Clock()

    remediator = make(
        tmp_path,
        clock,
        container,
        cooldown_seconds=0,
        max_restarts_per_hour=3,
    )

    processor = WebhookProcessor(
        cfg,
        execute=True,
        remediator=remediator,
    )

    for _ in range(3):

        result = processor.process(payload)

        assert result[0]["action"] == "restarted"

        clock.t += 10

    blocked = processor.process(payload)

    assert blocked[0]["action"] == "suppressed"
    assert "budget" in blocked[0]["detail"]
    assert container.restarts == 3


def test_unmanaged_container_refused(
    cfg, payload, tmp_path
):

    container = FakeContainer(
        "orders-2",
        managed=False,
    )

    processor = WebhookProcessor(
        cfg,
        execute=True,
        remediator=make(
            tmp_path,
            Clock(),
            container,
        ),
    )

    actions = processor.process(payload)

    assert actions[0]["action"] == "refused"
    assert container.restarts == 0


def test_docker_failure_handled(cfg, payload):

    remediator = Mock()

    remediator.remediate.side_effect = (
        DockerException("Docker unavailable")
    )

    processor = WebhookProcessor(
        cfg,
        execute=True,
        remediator=remediator,
    )

    actions = processor.process(payload)

    assert len(actions) == 1
    assert actions[0]["container"] == "orders-2"
    assert actions[0]["action"] == "error"
    assert "Docker unavailable" in actions[0]["detail"]
