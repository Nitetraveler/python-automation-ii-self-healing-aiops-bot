"""Alertmanager v4 webhook receiver for event-driven remediation."""

import ipaddress
import json
import logging
import os
import threading

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from docker.errors import DockerException

from aiops_bot.config import AppConfig
from aiops_bot.logging_setup import kv
from aiops_bot.prom import instance_to_service
from aiops_bot.remediate import Remediator


log = logging.getLogger("aiops_bot.webhook")

MAX_BODY_BYTES = 1024 * 1024


def parse_payload(payload):

    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")

    if payload.get("version") != "4":
        raise ValueError("expected Alertmanager payload version 4")

    alerts = payload.get("alerts")

    if not isinstance(alerts, list):
        raise ValueError("alerts must be a list")

    findings = {}

    for alert in alerts:

        if not isinstance(alert, dict):
            raise ValueError("each alert must be an object")

        if alert.get("status") != "firing":
            continue

        labels = alert.get("labels")

        if not isinstance(labels, dict):
            raise ValueError("firing alert requires labels")

        instance = labels.get("instance")

        if not isinstance(instance, str) or not instance.strip():
            raise ValueError("firing alert requires instance label")

        service = instance_to_service(instance)

        alertname = str(
            labels.get("alertname", "Alertmanager alert")
        )

        reason = f"Alertmanager firing: {alertname} ({instance})"

        findings.setdefault(service, [])

        if reason not in findings[service]:
            findings[service].append(reason)

    return findings


class WebhookProcessor:

    def __init__(
        self,
        cfg: AppConfig,
        execute: bool = False,
        remediator=None,
    ):

        self.services = {
            service.name: service
            for service in cfg.services
        }

        self.execute = execute

        self.remediator = (
            remediator
            if remediator is not None
            else Remediator(cfg.remediation)
        )

        self.lock = threading.Lock()

    def process(self, payload):

        findings = parse_payload(payload)

        actions = []

        with self.lock:

            for name, reasons in sorted(findings.items()):

                service = self.services.get(name)

                if service is None:

                    log.warning(
                        "unknown webhook service ignored",
                        extra=kv(service=name),
                    )

                    continue

                reason = "; ".join(reasons)

                try:

                    action = self.remediator.remediate(
                        service.container,
                        reason,
                        dry_run=not self.execute,
                    )

                except DockerException as exc:

                    action = {
                        "container": service.container,
                        "action": "error",
                        "detail": str(exc),
                    }

                actions.append(action)

                log.info(
                    "webhook action",
                    extra=kv(
                        service=name,
                        container=service.container,
                        action=action.get("action"),
                        detail=action.get("detail"),
                    ),
                )

        return actions


def serve_webhook(
    cfg: AppConfig,
    port: int = 9099,
    execute: bool = False,
):

    processor = WebhookProcessor(
        cfg,
        execute=execute,
    )

    allowed_peers = {"127.0.0.1"}

    for peer in os.environ.get(
        "AIOPS_WEBHOOK_ALLOWED_PEERS", ""
    ).split(","):

        if peer.strip():
            allowed_peers.add(
                str(ipaddress.IPv4Address(peer.strip()))
            )

    class Handler(BaseHTTPRequestHandler):

        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def log_message(self, fmt, *args):

            log.info(
                "webhook HTTP request",
                extra=kv(
                    peer=self.client_address[0],
                    request=fmt % args,
                ),
            )

        def respond(self, status, data):

            body = json.dumps(data).encode("utf-8")

            self.send_response(status)

            self.send_header(
                "Content-Type", "application/json"
            )

            self.send_header(
                "Content-Length", str(len(body))
            )

            self.end_headers()

            if self.command != "HEAD":
                self.wfile.write(body)

        def do_POST(self):

            if self.client_address[0] not in allowed_peers:

                self.respond(403, {
                    "error": "source not permitted"
                })

                return

            if self.path != "/alert":

                self.respond(404, {
                    "error": "unknown endpoint"
                })

                return

            try:

                size = int(
                    self.headers.get("Content-Length", "0")
                )

                if size <= 0:
                    raise ValueError("request body required")

                if size > MAX_BODY_BYTES:

                    self.respond(413, {
                        "error": "payload too large"
                    })

                    return

                payload = json.loads(
                    self.rfile.read(size)
                )

                actions = processor.process(payload)

            except (ValueError, UnicodeError) as exc:

                self.respond(400, {
                    "error": str(exc)
                })

                return

            except Exception:

                log.exception("webhook processing failed")

                self.respond(500, {
                    "error": "webhook processing failed"
                })

                return

            self.respond(200, actions)

        def method_not_allowed(self):

            self.respond(405, {
                "error": "only POST /alert is supported"
            })

        do_GET = method_not_allowed
        do_HEAD = method_not_allowed
        do_PUT = method_not_allowed
        do_PATCH = method_not_allowed
        do_DELETE = method_not_allowed
        do_OPTIONS = method_not_allowed

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        Handler,
    )

    log.info(
        "webhook server started",
        extra=kv(
            port=port,
            execute=execute,
            allowed_peers=sorted(allowed_peers),
        ),
    )

    try:

        server.serve_forever()

    except KeyboardInterrupt:

        pass

    finally:

        server.server_close()
        log.info("webhook server stopped")
