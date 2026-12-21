# MarketPulse
Financial market analytics, event processing and AI-powered insights.
## Development Environment

- Apache Kafka 4.1.2
- Docker Compose
- Single-node KRaft architecture
- GitHub Codespaces

### Start Kafka

```bash
docker compose up -d
```

### Verify Kafka readiness

```bash
docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list
```

### Run the integration smoke test

```bash
./scripts/kafka-smoke.sh
```

### Stop Kafka

```bash
docker compose stop
```

### Development Constraints

- Kafka is limited to 1 CPU and 1.5 GiB of container memory.
- JVM heap is limited to 512 MiB.
- Event retention is configured for 24 hours.
- Kafka is bound to localhost and must not be exposed publicly.
- No paid services are required for the current implementation.
- This configuration is intended for development, not produc
- No paid services are required for the current implementation.
- This configuration is intended for development, not production.
- Stop the Codespace after each session to conserve compute allowance.

## Historical Market Data

MarketPulse retrieves historical stock bars from Alpaca using the IEX feed by default.

### Configuration

Set the following GitHub Codespaces secrets:
- APCA_API_KEY_ID
- APCA_API_SECRET_KEY

Never commit credential values to the repository.

### Test API connectivity

```bash
python3 -m marketpulse.market_data
```

### Run offline unit tests

```bash
python3 -m unittest discover -s tests -v
```

The market data client supports bounded pagination, request timeouts,
retry handling and exponential backoff. No trading orders are submitted.
