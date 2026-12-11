# Engineering Architecture

**Author: Tariq Hussain**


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


## Application Modules

| Module | Responsibility |
|---|---|
| config.py | Pydantic configuration validation |
| logging_setup.py | Structured logging |
| health.py | Concurrent HTTP health checks |
| prom.py | Prometheus queries and metrics analytics |
| anomaly.py | Robust statistical anomaly detection |
| remediate.py | Guarded Docker remediation |
| pipeline.py | Integrated self-healing workflow |
| webhook.py | Alertmanager notification processing |
| cli.py | Typer command-line interface |

## Polling Pipeline

1. Observe application health.
2. Collect Prometheus metrics.
3. Detect statistical and rule-based anomalies.
4. Correlate findings by service.
5. Apply remediation guardrails.
6. Execute authorized remediation.
7. Verify post-restart health.
8. Persist JSON reports and audit logs.

## Statistical Detection

The rolling baseline excludes the current observation.
Median absolute deviation is scaled by 1.4826 with a minimum
scale of 0.001.

Latency detection requires a robust z-score of at least 3.0
and a latency of at least 0.5 seconds.

Absolute error-rate rules complement statistical detection,
because rolling baselines can adapt to persistent incidents.

## Event-Driven Pipeline

Prometheus evaluates the alert every five seconds.
The OrdersHighErrorRate condition must exceed 20% for
30 seconds.

Alertmanager groups notifications and delivers them to
POST /alert on port 9099.

The webhook maps firing alerts to configured services and
applies the same remediation guardrails.

## Graceful Degradation

The polling pipeline continues active HTTP checks when
Prometheus is unavailable. Missing metrics during an outage
must not be interpreted as normal application metrics.
