# Self-Healing AIOps Bot

### Python Automation Deep Dive II — Laboratory 90

**Author: Tariq Hussain**

![Python](https://img.shields.io/badge/Python-3.12.3-blue)
![Ubuntu](https://img.shields.io/badge/Ubuntu-24.04-orange)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-orange)
![Alertmanager](https://img.shields.io/badge/Alertmanager-v0.27.0-red)
![Tests](https://img.shields.io/badge/Tests-40%2F40-brightgreen)
![Validator](https://img.shields.io/badge/Validator-13%2F13-brightgreen)
![Completion](https://img.shields.io/badge/Completion-100%25-brightgreen)

An end-to-end AIOps engineering laboratory demonstrating
automated health monitoring, anomaly detection, incident
correlation, guarded Docker remediation and event-driven
self-healing.

## Executive Summary

![Executive acceptance](portfolio/graphics/01-executive-summary.png)


| Acceptance criterion | Verified result |
|---|---:|
| Main laboratory tasks | 8/8 |
| Challenge stages | 6/6 |
| Original validator | 13/13 |
| Automated tests | 40/40 |
| Event-driven recovery | 53 seconds |
| Authorized application restarts | 4 |
| Additional cooldown restarts | 0 |
| Professional graphics | 30 |
| Technical completion | 100% |


Verified on December 11, 2026.

## Architecture


```mermaid
flowchart TD
    L[Traffic Generator] --> O1[Orders Replica 1]
    L --> O2[Orders Replica 2]
    L --> O3[Orders Replica 3]
    O1 --> P[Prometheus]
    O2 --> P
    O3 --> P
    T[Systemd Timer] --> B[AIOps Pipeline]
    P --> B
    P --> A[Alertmanager]
    A --> W[Webhook Receiver]
    B --> G[Remediation Guardrails]
    W --> G
    G --> D[Docker Restart]
    D --> H[Application Recovery]
    B --> R[JSON Reports]
    W --> J[Audit Logs]
```


Polling and webhook execution modes were verified separately
to avoid concurrent updates to remediation state.

## Engineering Capabilities

- Strict Pydantic configuration validation.
- Concurrent HTTPX health monitoring.
- Tenacity bounded exponential retries.
- Prometheus and pandas metrics analytics.
- Median/MAD robust anomaly detection.
- Availability and error-rate detection rules.
- Service-level incident correlation.
- Guarded Docker container remediation.
- Persistent cooldown and hourly restart budgets.
- Graceful degradation during monitoring outages.
- Systemd scheduling and crash recovery.
- Alertmanager v4 webhook processing.
- Structured JSON logging and persistent reports.
- Automated regression and mutation testing.

## Concurrent Health Monitoring

Sequential checks took 2.54 seconds.
Concurrent checks took 1.49 seconds.

Observed speedup: approximately 1.70x.
Elapsed time reduction: approximately 41.3%.

![Concurrency performance](portfolio/graphics/06-concurrency-performance.png)

## Final Application Metrics


| Service | Requests/sec | Error rate | P95 latency |
|---|---:|---:|---:|
| orders-1 | 3.9273 | 0.0% | 91.8 ms |
| orders-2 | 3.9455 | 0.0% | 74.8 ms |
| orders-3 | 3.9455 | 0.0% | 85.7 ms |


![P95 response latency](portfolio/graphics/10-p95-response-latency.png)

These are verified laboratory measurements, not production
performance guarantees.

## Remediation Guardrails

![Remediation safety](portfolio/graphics/16-remediation-guardrails.png)

| Safety control | Configuration |
|---|---|
| Default execution mode | Dry-run |
| Docker allowlist | aiops.managed=true |
| Cooldown | 300 seconds |
| Hourly restart budget | 3 per container |
| Persistent state | Atomic JSON replacement |
| Webhook access | Source-IP allowlist |

## Automated Regression Testing

![Complete test suite](portfolio/graphics/28-complete-test-suite.png)

| Module | Passing tests |
|---|---:|
| Configuration | 6 |
| HTTP health monitoring | 5 |
| Anomaly detection | 5 |
| Docker remediation | 6 |
| CLI validation | 2 |
| Webhook processing | 15 |
| Authentic recorded notification | 1 |
| Total | 40 |

Mutation testing detected two expected failures after deliberately
breaking transport-error retry classification. All original tests
passed following byte-for-byte source restoration.

## Event-Driven Self-Healing

![Event-driven recovery](portfolio/graphics/29-event-driven-recovery.png)

Prometheus detected an error rate above 20% for 30 seconds.
Alertmanager delivered a genuine firing notification.
The webhook recovered orders-2 in 53 seconds without polling
timer involvement.

## Live Cooldown Protection

![Cooldown suppression](portfolio/graphics/30-live-cooldown-suppression.png)

The second fault occurred 104.635
seconds after the authorized restart.

Remediation was suppressed at
155.009 seconds.

No additional container restart occurred.

## Repository Structure

| Directory | Contents |
|---|---|
| src/aiops_bot | Packaged Python application |
| tests | Regression tests and payload fixtures |
| fleet | Reproducible Docker Compose fleet |
| challenge | Alertmanager integration and original baseline |
| systemd | Service and timer unit files |
| docs | Architecture, operations and security |
| portfolio | 30 verified evidence graphics |
| tools | Portfolio generation utilities |

## Quick Start

Run the following on a dedicated laboratory instance:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pip install --no-deps -e .
    aiops-bot validate-config
    python -m pytest -q

Start the fleet only on a fresh dedicated environment:

    docker build -t nimbus/orders:1.0 fleet/app
    docker compose -f fleet/compose.yaml up -d
    aiops-bot health
    aiops-bot metrics --json
    aiops-bot run

Allow sufficient Prometheus scrape history before running
statistical anomaly detection.

## Documentation

- [Engineering architecture](docs/ARCHITECTURE.md)
- [Operational runbook](docs/RUNBOOK.md)
- [Security and limitations](docs/SECURITY.md)
- [Verified acceptance results](docs/ACCEPTANCE.md)
- [Machine-readable results](docs/verified-results.json)
- [Complete portfolio gallery](portfolio/README.md)

## Project Status

All main tasks and challenge stages passed.
All 40 automated tests and 13 original acceptance checks passed.

This is a verified educational implementation, not a
production-ready autonomous remediation platform.

## Author

**Tariq Hussain**

AIOps engineering portfolio — Python automation, cloud-native
monitoring, incident management and self-healing infrastructure.
