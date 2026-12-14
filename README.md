<div align="center">
  <img width="250" height="250" alt="Notification System logo" src="https://github.com/user-attachments/assets/5460ba01-9b90-4958-9c70-2b2bf8393470" />
</div>

# 🔔 Notification System

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.122+-green.svg)](https://fastapi.tiangolo.com/)
[![Kafka](https://img.shields.io/badge/Kafka-7.5.0-orange.svg)](https://kafka.apache.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)](https://www.docker.com/)

An event-driven notification system built with microservices. A producer API
validates notification events and publishes them to **Apache Kafka**; a
consumer service reads them asynchronously, stores them in **MongoDB** and
exposes them through a REST API.

## Objective

To practice the core building blocks of event-driven backends:

- decoupling the write path (HTTP → Kafka) from processing (Kafka → database)
- async producers and consumers with `aiokafka`
- consumer groups, offsets and manual commits
- idempotent consumption: duplicates are rejected by a unique index on `event_id`
- resource lifecycle with FastAPI's `lifespan`
- startup resilience, with connection retries while Kafka is still booting

## Architecture

```mermaid
flowchart LR
    Client["HTTP client"] -->|"POST /api/v1/events"| Producer["notification-producer-api<br/>FastAPI · :8001"]
    Producer -->|"publish (acks)"| Kafka[["Kafka<br/>topic: notifications"]]
    Kafka -->|"consumer group"| Consumer["notification-service<br/>FastAPI · :8002"]
    Consumer -->|"insert (unique event_id)"| Mongo[("MongoDB<br/>notifications")]
    Client -->|"GET /notifications/{user_id}"| Consumer
```

| Service | Responsibility |
|---|---|
| `notification-producer-api` | Validates the request with Pydantic, adds `event_id` and `timestamp`, publishes to Kafka with `send_and_wait` and returns `202 Accepted` |
| `notification-service` | Background Kafka consumer that saves notifications idempotently, plus a paginated listing API and "mark as read" |
| Kafka + Zookeeper | Message broker (Confluent Platform 7.5) |
| MongoDB | Notification storage, indexed by `event_id` (unique) and `(user_id, timestamp)` |

## Tech stack

Python 3.12 · FastAPI · Uvicorn · aiokafka · Pydantic / pydantic-settings ·
Motor (async MongoDB) · Apache Kafka · Zookeeper · MongoDB · Docker Compose · uv

## Project structure

```
.
├── docker-compose.yaml
├── Makefile
└── notification-system/services/
    ├── notification-producer-api/
    │   └── src/notification_producer_api/
    │       ├── main.py                     # FastAPI app + lifespan (producer start/stop)
    │       ├── config.py                   # settings and logging
    │       ├── api/routes.py               # /api/v1/events endpoints
    │       ├── domain/events.py            # EventType enum and request model
    │       └── infrastructure/kafka_producer.py
    └── notification-service/
        └── src/notification_service/
            ├── main.py                     # FastAPI app + lifespan (DB + consumer)
            ├── api/routes.py               # notification listing and "mark as read"
            ├── services/notification_service.py
            ├── domain/models.py
            └── infrastructure/{kafka_consumer,database}.py
```

## Running locally

Requirements: Docker and Docker Compose.

```bash
make upbuild      # docker compose up --build
```

Wait 30–60 seconds for Kafka to finish starting, then:

```bash
curl http://localhost:8001/health   # producer
curl http://localhost:8002/health   # consumer
```

Other targets: `make up`, `make logs`, `make down`, `make destroy`.

## API

### Producer (`http://localhost:8001`)

**`POST /api/v1/events`** publishes an event to the `notifications` topic.

```bash
curl -X POST http://localhost:8001/api/v1/events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "notification.created",
    "user_id": "user-123",
    "payload": {"title": "Your order has shipped", "priority": "high"}
  }'
```

```json
{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_type": "notification.created",
  "timestamp": "2026-01-15T10:30:00",
  "status": "success"
}
```

**`GET /api/v1/events/types`** lists the supported event types:
`notification.created`, `notification.sent`, `notification.failed`,
`user.registered`, `user.updated`.

### Consumer (`http://localhost:8002`)

| Endpoint | Description |
|---|---|
| `GET /notifications/{user_id}?limit=10&skip=0` | A user's notifications, newest first (`limit` 1–50) |
| `PATCH /notifications/{event_id}/read?user_id=...` | Marks a notification as read; `404` if it does not exist for that user |

## Event format

```json
{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_type": "notification.created",
  "user_id": "user-123",
  "timestamp": "2026-01-15T10:30:00",
  "payload": {"title": "Your order has shipped"}
}
```

## Configuration

| Variable | Service | Default |
|---|---|---|
| `KAFKA_BOOTSTRAP_SERVERS` | both | `["kafka:9092"]` |
| `KAFKA_TOPIC` | consumer | `notifications` |
| `KAFKA_GROUP_ID` | consumer | `notification-service-group` |
| `MONGODB_URI` | consumer | `mongodb://localhost:27017` |
| `MONGODB_DATABASE` | consumer | `notifications_db` |

The MongoDB credentials in `docker-compose.yaml` (`root` / `password`) are for
local development only.

## Inspecting Kafka and MongoDB

```bash
# list topics
docker exec -it kafka kafka-topics --bootstrap-server localhost:9092 --list

# read the topic from the beginning
docker exec -it kafka kafka-console-consumer --bootstrap-server localhost:9092 \
  --topic notifications --from-beginning

# open a Mongo shell
docker exec -it mongodb_notification_system mongosh -u root -p password
```

## Roadmap

- [x] Docker Compose infrastructure: Kafka, Zookeeper, MongoDB
- [x] Producer API with validation, event IDs and timestamps
- [x] Consumer service with idempotent persistence and a listing API
- [ ] Retry policy and a Dead Letter Queue for failed events
- [ ] JWT authentication and rate limiting
- [ ] Unit and integration tests, CI pipeline
- [ ] Metrics and observability (Prometheus, Grafana), structured logging
