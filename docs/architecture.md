# System architecture and data flow

```mermaid
flowchart LR
    A[Seeded synthetic CSV files] --> B[Python data validation / ingest]
    B --> C[(SQLite local / PostgreSQL Docker)]
    C --> D[SQLAlchemy data access]
    D --> E[FastAPI REST backend]
    D --> F[Pandas descriptive analytics]
    D --> G[Scikit-learn sales forecasting]
    F --> E
    G --> E
    H[Local Markdown knowledge base] --> I[TF-IDF retrieval]
    I --> E
    J[(Milvus optional)] -. lexical-vector search .-> E
    K[Ollama optional] -. local generation .-> E
    E --> L[Streamlit + Plotly dashboard]
    E -. cache .-> M[(Redis optional)]
    E -. event mirror .-> N[(MongoDB optional)]
    C -. graph synchronization .-> O[(Neo4j optional)]
    O -. co-customer results .-> E
    C -. export aggregated facts .-> P[S3 / Snowflake optional]
```

## Data contract

`products` is one row per product, `customers` one row per fictional customer, and `orders` one row per order. Each order contains exactly one product (a deliberate simplification). Amounts are stored as integer cents. `events` stores idempotent event IDs and optional metadata.

## Consistency and idempotency

Orders are imported in a single SQL transaction. Re-running the importer skips previously seen customer, product and order IDs; invalid new rows roll back the transaction. Uniqueness constraints enforce order and event ID identity. Event payload replays with the same ID/data return a successful idempotent result; conflicting reuses return HTTP 409.

This is **not** a distributed transaction. MongoDB event mirroring happens **after** the successful SQL commit and can fail independently. Mirror failures are reported but do not roll back SQL. This approach would need an outbox and retries in production.

## Security design and limitations

All analytics GET routes and the local knowledge Q&A are public for demo use. Event ingestion and administrative endpoints require non-empty secret keys defined in environment variables. There is no full user login, API gateway, TLS termination, request quota, OAuth, PII processing, tenant separation, or advanced role hierarchy. Never expose this demonstration publicly with mutable endpoints or Ollama without adding these controls.

## Data science considerations

The revenue series is not adjusted for inflation or seasonality. Segmentation is rule-based. Forecasting uses one time-ordered 30-day holdout, reports a naive comparator, and demonstrates train/test discipline. To claim production-quality forecasting, add rolling-origin validation, drift checks, monitoring, data quality SLAs and uncertainty estimates.
