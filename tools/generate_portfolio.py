"""Generate 30 evidence-driven laboratory portfolio graphics."""

import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "portfolio" / "graphics"
OUT.mkdir(parents=True, exist_ok=True)

AUTHOR = "Tariq Hussain"

BG = "#081321"
PANEL = "#122338"
WHITE = "#F1F5F9"
MUTED = "#9CAFC4"
GREEN = "#34D399"
CYAN = "#38BDF8"
AMBER = "#FBBF24"
RED = "#FB7185"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 13,
    "text.color": WHITE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": WHITE,
})

index = []


def load(name):
    return json.loads(
        (ROOT / "evidence" / name).read_text()
    )


final = load("final-laboratory-summary.json")
metrics = load("challenge-final-metrics.json")
cooldown = load("challenge-c6-summary.json")
test_summary = load("task7-final-summary.json")

assert final["acceptance"] == "PASS"
assert final["automated_tests_passed"] == 40

names = [m["service"] for m in metrics]


def wrap(value, width=44):
    return textwrap.fill(str(value), width=width)


def base(number, title, subtitle, source):

    fig = plt.figure(
        figsize=(16, 9),
        dpi=100,
        facecolor=BG,
    )

    fig.text(
        .055, .952,
        f"LAB 90  /  AIOPS AUTOMATION  /  {number:02d}",
        fontsize=13,
        color=CYAN,
        weight="bold",
    )

    fig.text(
        .055, .877,
        title,
        fontsize=28,
        weight="bold",
    )

    fig.text(
        .055, .812,
        wrap(subtitle, 115),
        fontsize=13,
        color=MUTED,
        va="top",
    )

    fig.add_artist(
        plt.Line2D(
            [.055, .945], [.75, .75],
            color="#294057",
            linewidth=1.2,
            transform=fig.transFigure,
        )
    )

    fig.add_artist(
        plt.Line2D(
            [.055, .945], [.105, .105],
            color="#294057",
            linewidth=1.2,
            transform=fig.transFigure,
        )
    )

    fig.text(
        .055, .065,
        f"Author: {AUTHOR}",
        fontsize=12,
        weight="bold",
        color=WHITE,
    )

    fig.text(
        .055, .031,
        wrap(f"Evidence: {source}", 125),
        fontsize=9,
        color=MUTED,
    )

    fig.text(
        .945, .065,
        f"{number:02d} / 30",
        ha="right",
        color=CYAN,
        fontsize=12,
        weight="bold",
    )

    return fig


def save(fig, number, slug, title, source):

    path = OUT / f"{number:02d}-{slug}.png"

    fig.savefig(
        path,
        dpi=100,
        facecolor=BG,
        metadata={
            "Author": AUTHOR,
            "Title": title,
            "Description": source,
        },
    )

    plt.close(fig)

    with Image.open(path) as im:
        assert im.size == (1600, 900), im.size
        assert im.info.get("Author") == AUTHOR
        im.verify()

    index.append({
        "number": number,
        "file": path.name,
        "title": title,
        "source": source,
        "width": 1600,
        "height": 900,
        "author": AUTHOR,
    })

    print(f"PASS: {path.name}")


def cards(number, slug, title, subtitle, items, source):

    fig = base(number, title, subtitle, source)

    cols = 3 if len(items) in (3, 6) else 2
    rows = (len(items) + cols - 1) // cols

    gap = .022
    width = (.89 - gap * (cols - 1)) / cols
    height = min(.26, (.57 - gap * (rows - 1)) / rows)

    for i, (label, value, description) in enumerate(items):

        col = i % cols
        row = i // cols

        x = .055 + col * (width + gap)
        y = .716 - (row + 1) * height - row * gap

        fig.add_artist(
            FancyBboxPatch(
                (x, y),
                width,
                height,
                boxstyle="round,pad=0.004,rounding_size=0.012",
                linewidth=1,
                edgecolor="#294057",
                facecolor=PANEL,
                transform=fig.transFigure,
            )
        )

        fig.text(
            x + .018, y + height - .045,
            label.upper(),
            fontsize=11,
            color=MUTED,
            weight="bold",
        )

        value_size = 22 if len(value) <= 19 else 17

        fig.text(
            x + .018, y + height - .098,
            value,
            fontsize=value_size,
            color=GREEN,
            weight="bold",
        )

        fig.text(
            x + .018, y + height - .145,
            wrap(description, 32 if cols == 3 else 49),
            fontsize=12,
            va="top",
            color=WHITE,
        )

    save(fig, number, slug, title, source)


def bars(number, slug, title, subtitle, labels, values,
         unit, source, limit=None, colors=None):

    fig = base(number, title, subtitle, source)

    ax = fig.add_axes([.23, .20, .65, .48])
    ax.set_facecolor(BG)

    positions = list(range(len(labels)))

    maximum = limit or max(max(values) * 1.30, 1)

    palette = colors or [GREEN] * len(values)

    ax.barh(
        positions, values,
        color=palette,
        height=.48,
    )

    ax.set_yticks(positions, labels)
    ax.invert_yaxis()
    ax.set_xlim(0, maximum)
    ax.set_xlabel(unit)

    ax.grid(
        axis="x",
        alpha=.15,
        color=WHITE,
    )

    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_visible(False)

    for i, value in enumerate(values):

        label = f"{value:.3f}".rstrip("0").rstrip(".")

        ax.text(
            value + maximum * .025,
            i,
            label,
            va="center",
            color=WHITE,
            weight="bold",
            fontsize=15,
        )

    save(fig, number, slug, title, source)


# 01 — Executive acceptance dashboard

cards(
    1, "executive-summary",
    "Complete Laboratory Acceptance",
    "Verified technical completion of the main laboratory and Alertmanager challenge.",
    [
        ("Main tasks", "8 / 8", "All main tasks accepted"),
        ("Challenge stages", "6 / 6", "All challenge stages accepted"),
        ("Original validator", "13 / 13", "No failed acceptance checks"),
        ("Automated tests", "40 / 40", "Original and challenge regression suite"),
        ("Recovery time", f"{final['event_driven_recovery_seconds']} seconds", "Real event-driven application recovery"),
        ("Completion", "100%", "Final technical acceptance: PASS"),
    ],
    "final-laboratory-summary.json",
)

# 02 — Environment

cards(
    2, "environment",
    "Laboratory Engineering Environment",
    "Isolated Python development environment on the existing Ubuntu laboratory instance.",
    [
        ("Operating system", "Ubuntu 24.04", "Provider operating system preserved"),
        ("Python", "3.12.3", "Native Python with isolated virtual environment"),
        ("Containers", "Docker", "Docker Compose application fleet"),
        ("Dependencies", "Pinned", "Reproducible application dependency lock"),
    ],
    "Environment preparation and requirements-lock.txt",
)

# 03 — Fleet

cards(
    3, "fleet-architecture",
    "NimbusRetail Fleet Architecture",
    "Six-container extended laboratory with three application replicas and monitoring services.",
    [
        ("Application", "orders-1", "Host port 8001"),
        ("Application", "orders-2", "Host port 8002"),
        ("Application", "orders-3", "Host port 8003"),
        ("Traffic", "loadgen", "Continuous synthetic application requests"),
        ("Monitoring", "Prometheus", "Metrics and alert evaluation"),
        ("Notification", "Alertmanager", "Webhook notification delivery"),
    ],
    "challenge/compose.yaml",
)

# 04 — Configuration

cards(
    4, "configuration-validation",
    "Strict Configuration Validation",
    "Pydantic configuration validation prevents invalid settings from entering the runtime.",
    [
        ("Configuration tests", "6 / 6 PASS", "Valid defaults and strict rejection tests"),
        ("Retry bounds", "1 to 10", "Invalid retry counts rejected"),
        ("Service names", "Unique", "Duplicate service definitions rejected"),
        ("Unknown keys", "Forbidden", "Unexpected configuration fields rejected"),
    ],
    "task7-config-summary.json",
)

# 05 — Retry logic

cards(
    5, "retry-classification",
    "Resilient HTTP Retry Classification",
    "Bounded exponential retry behavior verified with mocked HTTP requests.",
    [
        ("Transport failure", "Retry", "Connection errors and read timeouts"),
        ("HTTP 503", "Retry", "Transient server-side failures"),
        ("HTTP 404", "No retry", "Non-transient client-side response"),
        ("Maximum attempts", "3", "Configured retry cap verified"),
    ],
    "tests/test_health.py and task7-health-summary.json",
)

# 06 — Concurrency

bars(
    6, "concurrency-performance",
    "Concurrent Health Check Performance",
    "Observed timing during the two-slow-replica exercise.",
    ["Sequential", "Concurrent"],
    [2.54, 1.49],
    "Elapsed time (seconds)",
    "Task 3 verified concurrent health-check exercise",
    colors=[AMBER, GREEN],
)

# 07 — Timeout sensitivity

bars(
    7, "timeout-sensitivity",
    "Timeout Configuration and False Positives",
    "Observed health-check duration under tight and normal timeout settings.",
    ["0.5s timeout", "2s timeout"],
    [2138.4, 1239.2],
    "Observed duration (milliseconds)",
    "Task 3 verified timeout sensitivity exercise",
    colors=[AMBER, GREEN],
)

# 08 — Prometheus

cards(
    8, "prometheus-analytics",
    "Prometheus Metrics Collection",
    "Application monitoring through instant and range queries with pandas processing.",
    [
        ("Scrape interval", "5 seconds", "Three application metrics endpoints"),
        ("Scrape targets", "3 / 3 UP", "All application targets operational"),
        ("Query window", "1 minute", "Request rate and error-ratio calculations"),
        ("Latency", "P95", "Histogram-based latency estimation"),
    ],
    "Prometheus configuration and final metrics evidence",
)

# 09 — Throughput

bars(
    9, "request-throughput",
    "Final Application Throughput",
    "Measured request rates for the three recovered application replicas.",
    names,
    [m["rps"] for m in metrics],
    "Requests per second",
    "challenge-final-metrics.json",
)

# 10 — P95

bars(
    10, "p95-response-latency",
    "Final P95 Response Latency",
    "All three replicas returned to normal latency after incident recovery.",
    names,
    [round(m["p95_s"] * 1000, 1) for m in metrics],
    "Latency (milliseconds)",
    "challenge-final-metrics.json",
)

# 11 — Errors

cards(
    11, "final-error-rates",
    "Final Error-Rate Verification",
    "Final metrics snapshot after incidents and historical error samples cleared.",
    [
        (
            m["service"],
            f"{m['error_rate'] * 100:.1f}%",
            "Observed HTTP error ratio",
        )
        for m in metrics
    ],
    "challenge-final-metrics.json",
)

# 12 — Robust statistics

cards(
    12, "robust-statistics",
    "Robust Statistical Anomaly Detection",
    "Median and median absolute deviation protect the detector against extreme values.",
    [
        ("Baseline", "Rolling median", "Uses historical observations"),
        ("Scale", "1.4826 x MAD", "Robust variability estimate"),
        ("Scale floor", "0.001", "Avoids division by zero"),
        ("Verified z-score", "10.0", "Zero-variance regression test passed"),
    ],
    "src/aiops_bot/anomaly.py and tests/test_anomaly.py",
)

# 13 — Latency detection

cards(
    13, "latency-anomaly",
    "Latency Anomaly Detection",
    "Statistical deviations must also cross the operational latency floor.",
    [
        ("Z-score threshold", "3.0", "Statistically significant deviation"),
        ("Latency floor", "0.5 seconds", "Suppresses insignificant absolute changes"),
        ("Warm-up", "12 points", "Historical baseline required"),
        ("Anomaly tests", "5 / 5 PASS", "Synthetic anomaly scenarios verified"),
    ],
    "tests/test_anomaly.py and task7-anomaly-summary.json",
)

# 14 — Baseline adaptation

cards(
    14, "baseline-adaptation",
    "Rolling Baseline Adaptation",
    "A persistent slowdown can eventually become part of the statistical baseline.",
    [
        ("Initial incident", "Detected", "Abrupt latency increase crosses the statistical threshold"),
        ("Persistent slowdown", "Adaptation", "Historical window gradually incorporates slow observations"),
        ("Operational safeguard", "SLO rules", "Absolute thresholds remain important"),
        ("Lesson", "Complementary rules", "Combine statistics with operational limits"),
    ],
    "Task 5 optional baseline adaptation exercise",
)

# 15 — Rule detection

cards(
    15, "anomaly-rules",
    "Multi-Signal Anomaly Detection",
    "Three complementary detection mechanisms cover different failure patterns.",
    [
        ("Availability", "Down", "Prometheus up metric indicates unavailable target"),
        ("Errors", "20% threshold", "High HTTP error ratio"),
        ("Latency", "Robust z-score", "Historical deviation and latency floor"),
    ],
    "src/aiops_bot/anomaly.py",
)

# 16 — Guardrails

cards(
    16, "remediation-guardrails",
    "Safe Automated Remediation",
    "Every remediation passes the same Docker authorization and restart guardrails.",
    [
        ("Authorization", "Label allowlist", "aiops.managed must be true"),
        ("Default mode", "Dry-run", "No restart without execution authorization"),
        ("Cooldown", "300 seconds", "Prevents immediate repeated restarts"),
        ("Hourly budget", "3 restarts", "Per-container rolling hourly limit"),
    ],
    "src/aiops_bot/remediate.py and config.yaml",
)

# 17 — Dry-run

cards(
    17, "dry-run-safety",
    "Dry-Run Safety Verification",
    "The proposed remediation was recorded without modifying live containers.",
    [
        ("Decision", "dry-run", "Would-restart action returned"),
        ("Container restart", "0", "Original container start times unchanged"),
        ("Budget consumption", "0", "Persistent restart history untouched"),
        ("Result", "PASS", "Default protection verified"),
    ],
    "Task 6 dry-run verification",
)

# 18 — Authorized restarts

bars(
    18, "authorized-restart-history",
    "Authorized Application Restart History",
    "Persistent restart history after all main tasks and challenge exercises.",
    list(final["restart_history"].keys()),
    list(final["restart_history"].values()),
    "Recorded authorized application restarts",
    "final-laboratory-summary.json",
    limit=3,
)

# 19 — Original tests

bars(
    19, "original-test-suite",
    "Original Automated Test Coverage",
    "All 24 original tests passed across five test modules.",
    ["Configuration", "HTTP health", "Anomaly", "Remediation", "CLI"],
    [
        test_summary["test_modules"]["test_config"],
        test_summary["test_modules"]["test_health"],
        test_summary["test_modules"]["test_anomaly"],
        test_summary["test_modules"]["test_remediate"],
        test_summary["test_modules"]["test_cli"],
    ],
    "Passing test cases",
    "task7-final-summary.json",
)

# 20 — Mutation

cards(
    20, "mutation-testing",
    "Mutation Testing and Source Restoration",
    "The regression suite detected deliberately broken transport-error retry logic.",
    [
        ("Original source", "24 / 24 PASS", "Healthy baseline test suite"),
        ("Mutated source", "2 expected failures", "Retry defect correctly detected"),
        ("Restoration", "Byte-for-byte", "Original source checksum verified"),
        ("Restored suite", "24 / 24 PASS", "No unexpected test failures"),
    ],
    "task7-mutation-summary.json and task7-final-summary.json",
)

# 21 — Pipeline

cards(
    21, "integrated-pipeline",
    "Integrated Self-Healing Pipeline",
    "A complete observation-to-report cycle executed by the packaged AIOps bot.",
    [
        ("Stage 01", "Observe", "Concurrent active health checks"),
        ("Stage 02", "Detect", "Prometheus and robust anomaly detection"),
        ("Stage 03", "Decide", "Correlate findings by service"),
        ("Stage 04", "Act", "Apply guarded remediation"),
        ("Stage 05", "Verify", "Check post-restart application health"),
        ("Stage 06", "Report", "Persist JSON report and audit logs"),
    ],
    "src/aiops_bot/pipeline.py",
)

# 22 — Deduplication

cards(
    22, "incident-correlation",
    "Incident Correlation and Deduplication",
    "Two independent incident signals generated one remediation for orders-3.",
    [
        ("Health signal", "HTTP 503", "Application health check failed"),
        ("Metrics signal", "High error rate", "Prometheus detected errors"),
        ("Action", "1 restart", "Service-level findings deduplicated"),
        ("Recovery", "HTTP 200", "Post-restart application verified"),
    ],
    "task8-incident-execute-report.json",
)

# 23 — Degradation

cards(
    23, "graceful-degradation",
    "Monitoring Outage Resilience",
    "The integrated pipeline completed successfully during a deliberate Prometheus outage.",
    [
        ("Monitoring API", "Unavailable", "Failure detected and logged"),
        ("Health checks", "Operational", "Application checks remained available"),
        ("Pipeline", "Completed", "Persistent report generated"),
        ("Restoration", "3 / 3 UP", "Monitoring targets recovered"),
    ],
    "task8-degraded-report.json and Task 8.3 verification",
)

# 24 — Systemd

cards(
    24, "systemd-scheduling",
    "Unattended Systemd Scheduling",
    "The integrated bot was installed as a oneshot service and recurring timer.",
    [
        ("Initial trigger", "15 seconds", "Timer activation delay"),
        ("Recurring cycle", "2 minutes", "Automated polling interval"),
        ("Execution timeout", "120 seconds", "Bounded service execution"),
        ("First scheduled run", "PASS", "JSON report and journal verified"),
    ],
    "systemd/aiops-bot.service and systemd/aiops-bot.timer",
)

# 25 — Crash recovery

cards(
    25, "systemd-crash-recovery",
    "Systemd-Managed Crash Recovery",
    "A stopped orders-1 replica was independently detected and recovered.",
    [
        ("Incident", "Container stopped", "orders-1 deliberately stopped"),
        ("Detection", "Automatic", "Health check identified unavailable replica"),
        ("Remediation", "1 restart", "Systemd-managed bot recovered container"),
        ("Verification", "Healthy", "HTTP 200 and persistent restart record"),
    ],
    "task8-automated-recovery-report.json",
)

# 26 — Alert rule

cards(
    26, "prometheus-alert-rule",
    "Prometheus Alert Rule Engineering",
    "The OrdersHighErrorRate rule extends polling with event-driven notification.",
    [
        ("Alert", "OrdersHighErrorRate", "Error-rate expression reused"),
        ("Threshold", "> 20%", "High application error ratio"),
        ("Duration", "30 seconds", "Condition must persist before firing"),
        ("Severity", "page", "Instance label retained for service routing"),
    ],
    "challenge/prometheus/orders.rules.yml",
)

# 27 — Alertmanager

cards(
    27, "alertmanager-routing",
    "Alertmanager Notification Routing",
    "Prometheus sends alerts to Alertmanager for delivery to the guarded Python receiver.",
    [
        ("Version", "v0.27.0", "Required Alertmanager release"),
        ("Group wait", "5 seconds", "Initial notification grouping delay"),
        ("Receiver", "POST /alert", "Webhook endpoint on port 9099"),
        ("Payload", "Version 4", "Firing alerts mapped to configured services"),
    ],
    "challenge/alertmanager/alertmanager.yml",
)

# 28 — Final tests

bars(
    28, "complete-test-suite",
    "Complete Automated Regression Suite",
    "The original tests and challenge tests all passed, including a captured live payload.",
    ["Original tests", "Challenge tests", "Complete suite"],
    [
        final["original_automated_tests"],
        final["challenge_automated_tests"],
        final["automated_tests_passed"],
    ],
    "Passing test cases",
    "final-laboratory-summary.json",
    limit=48,
    colors=[CYAN, CYAN, GREEN],
)

# 29 — Event-driven recovery

cards(
    29, "event-driven-recovery",
    "Live Event-Driven Self-Healing",
    "A real Prometheus firing alert triggered Alertmanager webhook remediation.",
    [
        ("Recovery duration", f"{final['event_driven_recovery_seconds']} seconds", "Fault injection to observed healthy response"),
        ("Authorized restart", "1", "Only orders-2 restarted"),
        ("Timer involvement", "None", "Polling timer paused throughout exercise"),
        ("Payload evidence", "Captured", "Authentic Alertmanager v4 fixture verified"),
    ],
    "Challenge C5 and final-laboratory-summary.json",
)

# 30 — Cooldown timeline

fig = base(
    30,
    "Live Cooldown Suppression",
    "A second incident was suppressed before the five-minute restart cooldown expired.",
    "challenge-c6-summary.json",
)

ax = fig.add_axes([.10, .37, .80, .28])
ax.set_facecolor(BG)

fault = cooldown["fault_after_restart_seconds"]
suppression = cooldown["suppression_after_restart_seconds"]
deadline = cooldown["cooldown_seconds"]

ax.hlines(
    0, 0, deadline,
    linewidth=12,
    color="#294057",
)

ax.hlines(
    0, 0, suppression,
    linewidth=12,
    color=GREEN,
)

points = [
    (0, "Authorized restart", CYAN, .35),
    (fault, f"Second fault\n{fault:.3f}s", AMBER, .35),
    (suppression, f"Suppressed\n{suppression:.3f}s", GREEN, -.42),
    (deadline, "Cooldown ends\n300s", WHITE, .35),
]

for value, label, color, y in points:

    ax.scatter(
        [value], [0],
        color=color,
        s=180,
        zorder=3,
    )

    ax.annotate(
        label,
        (value, 0),
        xytext=(value, y),
        ha="center",
        color=color,
        fontsize=12,
        weight="bold",
        arrowprops={
            "arrowstyle": "-",
            "color": color,
        },
    )

ax.set_xlim(-20, 320)
ax.set_ylim(-.65, .65)
ax.set_yticks([])
ax.set_xticks([0, 60, 120, 180, 240, 300])
ax.set_xlabel("Seconds since authorized restart")

for spine in ax.spines.values():
    spine.set_visible(False)

fig.text(
    .12, .24,
    f"{suppression - fault:.3f}s",
    fontsize=29,
    color=GREEN,
    weight="bold",
)

fig.text(
    .12, .205,
    "Fault-to-suppression duration",
    color=MUTED,
    fontsize=13,
)

fig.text(
    .63, .24,
    "0 additional restarts",
    fontsize=24,
    color=GREEN,
    weight="bold",
)

fig.text(
    .63, .205,
    "Restart budget preserved",
    color=MUTED,
    fontsize=13,
)

save(
    fig, 30,
    "live-cooldown-suppression",
    "Live Cooldown Suppression",
    "challenge-c6-summary.json",
)

assert len(index) == 30

(ROOT / "portfolio" / "index.json").write_text(
    json.dumps({
        "author": AUTHOR,
        "laboratory": final["laboratory"],
        "graphic_count": len(index),
        "resolution": "1600x900",
        "graphics": index,
    }, indent=2) + "\n"
)

print("==============================================")
print(" ALL 30 PORTFOLIO GRAPHICS GENERATED")
print(" AUTHOR: TARIQ HUSSAIN")
print(" RESOLUTION: 1600 x 900")
print("==============================================")
