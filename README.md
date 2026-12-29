# MyStore

An event-driven **Indian retail marketplace prototype** exploring reliable multi-seller checkout, Hinglish product search, and real-time event observability.

**[Hosted storefront (availability not verified)](https://online-store-cd1p.onrender.com)** · [Architecture](#architecture) · [Run locally](#run-locally) · [Search evaluation](#search-evaluation) · [Tests](#tests)

### Why build it?

Retail search must understand local terminology and typos, while checkout must cope with concurrent buyers and keep inventory, invoices, and search in sync. MyStore brings both problems into a single working prototype with a live event pipeline view.

| Feature | What the code implements |
|---|---|
| Hinglish search | Query normalization, quantity and price intent, BM25 and 384-dimensional BGE vector retrieval, reciprocal rank fusion |
| Checkout | Guarded SQL stock updates with order and outbox writes in one database transaction |
| Event pipeline | Kafka outbox relay, consumer retries, idempotency records and an SSE dashboard |
| Multi-seller orders | Sub-orders, invoice generation, combined PDF downloads and notification records |
| Returns & try-on | Return policy/state machine, admin returns UI and optional camera/AI try-on |

## Architecture

```mermaid
flowchart TD
    UI["Storefront and pipeline dashboard"] --> API["FastAPI"]
    API --> Search["Query normalization and search"]
    Search --> OS["OpenSearch: BM25 + kNN"]
    Search --> PG["PostgreSQL fallback"]
    API --> Checkout["Checkout transaction"]
    Checkout --> PG
    PG --> Outbox["Transactional outbox"]
    Outbox --> Kafka["Kafka"]
    Kafka --> Invoice["Invoice consumer"]
    Kafka --> Notification["Notification consumer"]
    Kafka --> Sync["Search sync consumer"]
    Sync --> OS
    Invoice --> PG
    Notification --> PG
```

The storefront is served by FastAPI/Jinja, not the legacy Next.js package manifest. Managed Aiven PostgreSQL, Kafka and OpenSearch were selected for the service architecture. The guarded update condition prevents insufficient-stock deductions; transaction and consumer behavior still need integration/concurrency testing against a disposable database and broker.

## Demo walkthrough

1. Open the storefront and search for `sasta phone` or `do kg atta`.
2. Demonstrate price/category/stock filters and the rewritten query.
3. In a **disposable test environment**, add items from different sellers and check out; inspect sub-orders and invoice status.
4. Open `/pipeline` to follow the order through the outbox/consumer pipeline. Use the 10-buyer stress demonstration only on test data.
5. Inspect the returns workflow in the [returns guide](docs/RETURNS.md).

## Run locally

Requires Python 3.12 and **test-only** PostgreSQL, Kafka (TLS CA and credentials) and OpenSearch (kNN enabled). Optional AI try-on requires your own Decart credentials; it is disabled by default. The first embedding request may download the BGE model.

```bash
git clone https://github.com/yograjd30/online-store.git
cd online-store
cp .env.example .env                  # PowerShell: Copy-Item .env.example .env
# Edit .env with credentials for your disposable services.
cd backend
python -m venv .venv
source .venv/bin/activate              # PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m alembic upgrade head
python -m scripts.seed
python -m scripts.sync_opensearch
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Seeding and indexing write data to configured services. Never point these commands, the acceptance scripts, or the stress test at a real customer database.

- Storefront: http://localhost:8000/
- Pipeline: http://localhost:8000/pipeline
- API explorer: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Search evaluation

The [historical scorecard](backend/scorecard_results.json) contains 30 manually labeled retail queries, divided into 15 tuning and 15 held-out examples (typos, Hinglish and synonyms).

| Held-out strategy | Hit@5 | MRR |
|---|---:|---:|
| BM25 only | 86.67% | 0.7833 |
| Vector only | 86.67% | 0.7833 |
| Hybrid | 86.67% | 0.7833 |

The script historically calls this metric Recall@5, but computes the fraction of queries with at least one matching SKU in the top five (Hit@5). It is not item-level recall. All three reported results tie; they do **not** establish hybrid superiority. The old traces do not identify the executed engine, so a shared fallback could explain the identical scores. These numbers are historical, not freshly verified performance guarantees.

To reproduce on a disposable seeded/indexed environment, run from `backend/`:

```bash
python -m scripts.search_scorecard
```

The updated evaluator checks the actual retrieval mode and rejects runs using fallback rather than treating them as valid comparisons. Re-evaluate on a larger independently labeled dataset, report latency and error rates, and retain per-query engine evidence before drawing performance conclusions.

## Tests

Run mocked unit tests without external resources or credentials:

```bash
cd backend
python -m pip install -r requirements-test.txt
python -m pytest tests -q
```

The suite covers query normalization, filter parity, sorting/facets and benchmark mode detection. GitHub Actions runs it on Python 3.12. Tests use inert local addresses and mock I/O, not live checkout transactions.

Integration scripts under `backend/scripts/` cover checkout, idempotency, returns, try-on and other service interactions. They may write data. Run only against isolated services, with test credentials, after reviewing their setup.

## Security and limitations

- Prototype/demo only; authentication, authorization, session management, customer data isolation, upload security, abuse prevention and rate limits require a production security review.
- Admin access and AI try-on are disabled until explicit secrets are configured. Never commit credentials; rotate/revoke any credentials previously in source history and audit existing deployments.
- Kafka delivery can repeat; idempotency records reduce duplicate work but do not guarantee global exactly-once delivery. Notification records are not evidence that real delivery succeeded.
- Invoice/GST logic is illustrative, not validated legal or tax compliance. Payment processing and regulatory compliance are not verified.
- Search quality, availability, latency, concurrency behavior and full integration need fresh controlled testing. No production guarantees are claimed.

## Contribution and attribution

The repository records Yograj D as a contributor in Git history. Consult the [commit history](https://github.com/yograjd30/online-store/commits/) for the implementation changes and code ownership. The portfolio demonstrates the project as a whole; it does not assign unverified individual responsibility for each subsystem.

## More technical documentation

- [Returns lifecycle](docs/RETURNS.md)
- [Try-on asset guide](docs/TRYON_ASSETS.md)
- [Add a try-on product](docs/ADD_TRYON_PRODUCT.md)
- [Try-on coverage](docs/TRYON_COVERAGE.md)
