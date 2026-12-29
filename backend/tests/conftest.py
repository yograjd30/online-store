"""Always point unit-test imports at inert local addresses, never a user's .env."""
import os

# Engine creation is lazy. Tests must mock all external I/O.
os.environ.update(
    PG_URL="postgresql://test:test@127.0.0.1:5432/test",
    OPENSEARCH_URL="http://127.0.0.1:9200",
    KAFKA_BROKER="127.0.0.1:9092",
    KAFKA_USER="test",
    KAFKA_PASSWORD="test",
    DECART_API_KEY="",
    ADMIN_API_KEY="",
)
