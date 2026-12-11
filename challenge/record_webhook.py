"""Record real Alertmanager notifications during lab acceptance."""

import json
import sys
import uuid
from pathlib import Path

from aiops_bot import webhook
from aiops_bot.cli import app

original_parser = webhook.parse_payload

capture_dir = Path("challenge/captured-payloads")

capture_dir.mkdir(parents=True, exist_ok=True)


def recording_parser(payload):

    findings = original_parser(payload)

    path = capture_dir / f"payload-{uuid.uuid4().hex}.json"

    path.write_text(
        json.dumps(payload, indent=2) + "\n"
    )

    return findings


webhook.parse_payload = recording_parser

sys.argv[0] = "aiops-bot"

app()
