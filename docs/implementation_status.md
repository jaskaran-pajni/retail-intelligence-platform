# Handwritten roadmap → implementation map

| Technology or topic in sketch | Status | Where |
|---|---|---|
| Python | Implemented | `api`, `pipeline`, `dashboard` |
| NumPy / Pandas | Implemented | Synthetic data, aggregates, forecast features |
| Plotly | Implemented | Streamlit interactive figures |
| Matplotlib | Implemented | `pipeline/export_charts.py`; exported PNG figures |
| SQL / PostgreSQL | Implemented (Postgres opt-in) | SQLAlchemy + `compose.yaml`, `sql/` |
| MySQL | Not implemented | Alternative SQL backend could be added later |
| NoSQL / MongoDB | Optional integration implemented | `integrations/mongo_events.py` |
| Redis cache | Optional integration implemented | `integrations/cache.py` |
| Snowflake | Optional export connector (not tested live) | `pipeline/export_warehouse.py` |
| AWS | Optional S3 export (not tested live) | `pipeline/export_warehouse.py` |
| Streamlit frontend | Implemented | `dashboard/app.py` |
| FastAPI backend | Implemented | `api/main.py` |
| Advanced ML | Implemented basic forecast | `api/forecast.py` |
| GenAI / RAG | Retrieval works offline; Ollama optional | `api/rag.py`, knowledge docs |
| Vector DB Milvus | Optional adapter (not tested live) | `integrations/milvus_store.py` |
| Graph DB Neo4j | Optional adapter (not tested live) | `integrations/graph.py` |
| Atomicity / consistency | SQL transactions | `pipeline/bootstrap.py` |
| Idempotency | CSV ingest and event API | `pipeline/bootstrap.py`, `api/main.py` |
| Statistics | Descriptive metrics | `/api/statistics` |
| DBA / roles | PostgreSQL illustrative read-only role SQL | `sql/postgres_roles.sql` |
| Excel / Power BI / Tableau | CSV export for external BI | `pipeline/export_warehouse.py` |

The original sketch is a **list of concepts, not a complete feature specification**. This project gives those concepts a coherent retail-analytics use case. Only default core features and local tests are verified here; external services require their own installation and testing. Do not claim all listed tools are production deployments.
