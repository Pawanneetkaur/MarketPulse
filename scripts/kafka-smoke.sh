#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

topic="marketpulse.smoke.$(date +%s).$$"
expected='{"type":"smoke_test","message":"Hello Kafka"}'

kafka() {
    docker compose exec -T kafka "/opt/kafka/bin/$1.sh" \
        --bootstrap-server localhost:9092 "${@:2}"
}

kafka kafka-topics --create \
    --topic "$topic" \
    --partitions 1 \
    --replication-factor 1

trap 'kafka kafka-topics --delete --topic "$topic"' EXIT

printf '%s\n' "$expected" |
    kafka kafka-console-producer --topic "$topic"

actual=$(kafka kafka-console-consumer \
    --topic "$topic" \
    --from-beginning \
    --max-messages 1 \
    --timeout-ms 15000)

if [[ "$actual" != "$expected" ]]; then
    echo "FAIL: Unexpected message: $actual"
    exit 1
fi
echo "PASS: Kafka smoke test"
