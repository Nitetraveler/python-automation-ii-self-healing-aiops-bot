# Operational Runbook

**Author: Tariq Hussain**

## Prerequisites

Dedicated Ubuntu laboratory instance, Python 3.12, Docker,
Docker Compose, Git, curl, jq and systemd.

## Installation

    cd ~/aiops-bot
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pip install --no-deps -e .
    python -m pip check
    python -m pytest -q

## Extended Fleet

On a fresh dedicated laboratory:

    docker build -t nimbus/orders:1.0 fleet/app
    docker compose -f fleet/compose.yaml up -d

## Operational Checks

    aiops-bot validate-config
    aiops-bot health
    aiops-bot metrics --json
    aiops-bot detect
    aiops-bot run

## Scheduled Remediation

Review and adapt the User, Group, WorkingDirectory and
ExecStart settings in the supplied systemd service.

The original service uses execution mode and can restart
authorized application containers.

After reviewing these settings:

    sudo install -m 0644 systemd/aiops-bot.service /etc/systemd/system/
    sudo install -m 0644 systemd/aiops-bot.timer /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now aiops-bot.timer

## Event-Driven Remediation

Pause polling and wait for the active oneshot cycle to finish:

    sudo systemctl stop aiops-bot.timer
    systemctl is-active aiops-bot.service

Do not continue until the service is inactive.

Authorize only the expected Alertmanager source address:

    export AIOPS_WEBHOOK_ALLOWED_PEERS=$(docker inspect alertmanager --format '{{json .NetworkSettings.Networks}}' | jq -r '[.[].IPAddress | select(length > 0)] | join(",")')

Start in dry-run mode:

    aiops-bot serve-webhook --port 9099

Execution mode requires explicit authorization:

    aiops-bot serve-webhook --port 9099 --execute

Keep port 9099 closed to public inbound traffic.

Never run both execution-mode remediation mechanisms
simultaneously.

## Original Validator

The unchanged validator expects five running fleet containers,
the original ~/fleet and ~/aiops-bot directory layout,
recorded remediation history, generated reports and an
active systemd timer.

The original fleet configuration is preserved under
challenge/original-fleet.

    ./validate_lab.sh

The verified original result was passed=13 failed=0.

## Shutdown

Stop the webhook and disable the laboratory timer.
Wait for active remediation to finish before stopping the fleet.

    sudo systemctl disable --now aiops-bot.timer
    docker compose -f fleet/compose.yaml down

Preserve source, evidence and state before deleting storage.

## Portfolio Reproduction

The complete portfolio gallery is included in the repository.
Regeneration requires the original private laboratory evidence
directory, plus the isolated portfolio dependency lock.

    python3 -m venv .portfolio-venv
    .portfolio-venv/bin/pip install -r portfolio/requirements-lock.txt
    .portfolio-venv/bin/python tools/generate_portfolio.py
