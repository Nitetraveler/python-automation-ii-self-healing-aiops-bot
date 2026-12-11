#!/usr/bin/env bash
set -euo pipefail

svc="${1:?usage: fault.sh <orders-1|orders-2|orders-3|all> <ok|slow|fail|flaky>}"
mode="${2:?usage: fault.sh <service|all> <ok|slow|fail|flaky>}"

case "$mode" in
    ok|slow|fail|flaky) ;;
    *) echo "Invalid fault mode: $mode" >&2; exit 2 ;;
esac

declare -A PORTS=(
    [orders-1]=8001
    [orders-2]=8002
    [orders-3]=8003
)

targets=("$svc")

if [ "$svc" = "all" ]; then
    targets=(orders-1 orders-2 orders-3)
fi

for t in "${targets[@]}"; do
    port="${PORTS[$t]:?unknown service $t}"

    printf '%s -> ' "$t"

    curl -fsS --max-time 5 \
        -X POST \
        -H 'Content-Type: application/json' \
        -d "{\"mode\":\"$mode\"}" \
        "http://127.0.0.1:${port}/admin/mode"
done
