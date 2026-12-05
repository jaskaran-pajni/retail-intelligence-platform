# Build validation report — 2026-11-18

## Verified locally

- Synthetic CSV generation: 240 customers, 20 products, 4,200 orders.
- Transactional SQL import created these entities successfully in SQLite.
- Reimport of the same files adds 0 rows (idempotent).
- Python source trees passed `compileall`.
- 15 automated offline pytest tests passed, including FastAPI request tests with an in-memory SQL database.
- Core sample metrics were verified: CAD 269,829.94 recognized revenue, CAD 135,012.34 gross profit, 3,840 revenue-eligible orders, 5.26% return rate.
- Model baseline example: one-step holdout MAE CAD 193.25 vs CAD 247.66 seasonal baseline.

## Not verified in the build environment

- Live Streamlit browser app: Streamlit was not installed in this environment; attempted dependency installation failed due to blocked package-network access. Its Python source was successfully compiled.
- Docker Compose startup: no Docker Engine was available in this environment.
- Real PostgreSQL service, Redis, MongoDB, Milvus, Neo4j, Snowflake, AWS S3 or Ollama connectivity and credentials.
- Production security, performance, multi-user concurrency, production data compatibility or external deployment.

**Interpretation:** The offline core backend, pipeline, ML and RAG have passed automated local tests. Install dependencies on your Windows machine and run the dashboard to validate the full UI and any advanced add-ons in your own environment. Do not claim all optional systems were live-tested.
