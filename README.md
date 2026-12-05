# Retail Intelligence Platform

**Python · Data Engineering · SQL · FastAPI · Streamlit · ML Forecasting · Document RAG**

An end-to-end, portfolio-ready analytics application that turns synthetic retail order data into decision-friendly dashboards and APIs. It demonstrates a reproducible data pipeline, transactional SQL, user-facing analytics, a time-aware sales forecast and evidence-linked question answering over a project knowledge base.

> **Important:** All sample data, customers, policies, transactions, forecasts and business outcomes are **fictional**. This is an educational portfolio project, not a deployed retail service.

## 🌐 Public cloud deployment

To make the project accessible after your computer shuts down, use the included **Render + Streamlit Community Cloud** configuration. Follow [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for the exact GitHub, Render, and Streamlit steps. This archive is deployment-ready but is **not already published**.


## Example visualizations (generated from synthetic records)

![Demo monthly revenue chart](docs/assets/revenue_trend.png)

![Demo category revenue breakdown](docs/assets/category_revenue.png)

These are **static Matplotlib exports**, not screenshots of the Streamlit UI. Run `python -m pipeline.export_charts` to regenerate them from the current database.

## What you get

- **Data pipeline:** reproducible CSV generation and validated, idempotent SQL import.
- **Database:** SQLite for a zero-configuration local demo; PostgreSQL with Docker Compose.
- **Backend:** FastAPI analytics, order explorer, forecasting, product co-purchases, events and document Q&A. Visit `http://127.0.0.1:8000/docs` for Swagger UI.
- **Dashboard:** Streamlit/Plotly revenue, AOV, margins, return rate, region/channel breakdown, segmentation, model vs baseline comparison, RAG sources.
- **Machine learning:** random forest daily revenue forecast; 30-day chronological holdout with a seasonal-naive benchmark.
- **Knowledge RAG:** TF-IDF retrieval from local Markdown docs, explicit excerpts/source filenames. Optional local Ollama responses; no account or external LLM key required.
- **Advanced integrations (opt-in):** Redis cache, MongoDB event mirror, Neo4j co-customer graph, Milvus vector store (hashed lexical vectors), AWS S3 export and Snowflake export.
- **Engineering:** input validation, transaction rollback, idempotency, optional API keys, Dockerfiles, SQL examples, and automated pytest checks.

The broader handwritten roadmap includes tools that are not needed in the core application. See [`docs/implementation_status.md`](docs/implementation_status.md) for the exact **implemented vs optional vs not implemented** table. Optional external connectors have not been live-tested against their services in this build.

## Architecture

```mermaid
flowchart LR
  A[Synthetic CSV] --> B[Python validation + idempotent load]
  B --> C[(SQLite or PostgreSQL)]
  C --> D[SQLAlchemy + Pandas]
  D --> E[FastAPI REST API]
  D --> F[Scikit-learn forecast]
  F --> E
  G[Markdown policies / KPI docs] --> H[TF-IDF / optional Milvus]
  H --> E
  I[Optional Ollama] --> E
  E --> J[Streamlit + Plotly]
  E -. optional .-> K[(Redis / MongoDB / Neo4j)]
  C -. optional exports .-> L[S3 / Snowflake / BI CSV]
```

## Quick start — Windows PowerShell (recommended)

**Easiest Windows option:** double-click `setup_windows.bat` to create the Python environment and load demo data. Then open `run_api.bat` and `run_dashboard.bat` (in that order). Keep both terminal windows open. The scripts require Python 3.12 and internet access to install dependencies.

**Or set everything up manually:**

Install **Python 3.12** first. The repo has an included synthetic dataset, so generating new data is optional. From the unzipped project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m pipeline.bootstrap
uvicorn api.main:app --reload
```

Leave that terminal open. Open a **second PowerShell** in the same directory:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run dashboard/app.py
```

Open:

| Component | URL |
| --- | --- |
| Dashboard | http://localhost:8501 |
| Interactive API docs | http://127.0.0.1:8000/docs |
| Health status | http://127.0.0.1:8000/health |

If your system prevents PowerShell venv activation, run the environment's `python.exe` directly or use an appropriately scoped execution-policy setting. If `py -3.12` cannot find Python, install Python 3.12 or use a supported version already installed. Use the same environment for backend and frontend to avoid missing-package errors.

## Quick start — macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m pipeline.bootstrap
uvicorn api.main:app --reload
```

Run in a second terminal with the same activated venv:

```bash
python -m streamlit run dashboard/app.py
```

## Or run with Docker and PostgreSQL

With Docker Desktop / Docker Engine with Compose installed:

```bash
docker compose up --build
```

Then open the same dashboard and API URLs. Docker Compose starts a real PostgreSQL server, imports the provided CSV file into it, and launches the backend and dashboard. **Docker is not required for the local SQLite method.** The Compose database credentials are for local development only; change them before exposing anything on the internet. If ports 5432/8000/8501 are in use, change their host-side mappings in `compose.yaml`.

To stop: `docker compose down`. To reset **Docker data** and remove the associated database volume: `docker compose down -v` (destructive).

## Try the API

```bash
curl http://127.0.0.1:8000/health
curl 'http://127.0.0.1:8000/api/overview?days=180'
curl 'http://127.0.0.1:8000/api/trends?days=365&granularity=month'
curl 'http://127.0.0.1:8000/api/forecast?horizon=14'
curl -X POST http://127.0.0.1:8000/api/ask \
     -H 'Content-Type: application/json' \
     -d '{"question":"How is the return rate calculated?"}'
```

Use Swagger at `/docs` if Windows PowerShell treats `curl` differently. All default read-only endpoints work without keys. Admin and event-write routes stay disabled unless you explicitly configure `ADMIN_API_KEY` or `EVENT_API_KEY` in `.env` and provide matching headers (`X-Admin-Key`, `X-Event-Key`). Never commit `.env`.

## Running tests and regenerating data

```bash
python -m compileall -q api pipeline dashboard integrations
python -m pytest -q
python -m pipeline.generate_data --seed 42 --orders 4200
python -m pipeline.bootstrap
python -m pipeline.export_charts
```

The generator overwrites only the CSVs. The importer **does not** silently overwrite existing SQL IDs. If you intentionally want the database to match a new generated dataset, run `python -m pipeline.bootstrap --reset` (destructive: drops this application's tables and deletes prior events). Never run `--reset` against a real database without a backup.

## Dashboard sections

1. **Executive dashboard:** revenue, orders, AOV, gross profit, margin, returns, customers; trend and geographic breakdown.
2. **Forecast & statistics:** revenue forecasting model, one-step held-out MAE vs seasonal baseline; weekday/weekend mean and standard deviation.
3. **Ask the knowledge base:** retriever citations and optional local generation; does **not** query live SQL metrics from the user's question.
4. **Customer & product insights:** heuristic RFM-style segments, product rankings, same-customer product recommendations.
5. **Architecture:** technologies, dataflow and optional integrations.

Revenue counts only completed/shipped orders. Returned/cancelled orders are not recognized as revenue. Monetary data is held in integer cents and displayed as **CAD**. The default time filter ends on the last data timestamp, not today's date. See `docs/knowledge/kpi_definitions.md` for the metric contract.

## Optional add-ons (advanced)

### 1. PostgreSQL / SQL / DBA role

`docker compose up --build` already provides PostgreSQL. The SQL examples are in `sql/analytics.sql` and the illustrative read-only analytics role in `sql/postgres_roles.sql`. SQLAlchemy supports switching from SQLite using:

```env
DATABASE_URL=postgresql+psycopg://retail:retail@localhost:5432/retail
```

For host-run Python using Docker's PostgreSQL, run `docker compose up -d db` first, configure the above URL in `.env`, and run `python -m pipeline.bootstrap` before launching the app.

### 2. Redis (optional response cache)

Start Redis: `docker compose --profile cache up -d redis`. When running API **on your host** set `REDIS_URL=redis://localhost:6379/0`. When running the API **in Docker**, use `REDIS_URL=redis://redis:6379/0 docker compose --profile cache up --build` in a Unix shell (or set `REDIS_URL` in your Compose `.env`). Cache lookups fail open to SQL and expire after 60 seconds. Redis is not required.

### 3. MongoDB (optional NoSQL event mirror)

Start MongoDB: `docker compose --profile events up -d mongo`. Set `MONGODB_URI=mongodb://localhost:27017` for host-run API or `mongodb://mongo:27017` inside Docker. Set a non-empty `EVENT_API_KEY` and send `POST /api/events` with the `X-Event-Key` header. The event is committed to SQL first; MongoDB mirroring is **best effort** and not atomic with SQL. Real production sync would require an outbox.

### 4. Neo4j graph (optional)

```bash
python -m pip install 'neo4j>=5.20,<7'
docker compose --profile graph up -d neo4j
```

Set `NEO4J_URI=bolt://localhost:7687`, `NEO4J_USER=neo4j`, `NEO4J_PASSWORD=devpass123` (demo credential) in `.env` for a host-run app, then run:

```bash
python -m pipeline.sync_graph
```

When configured, `/api/recommendations/{product_id}` uses the graph if connectivity works; otherwise it falls back to SQL. The diagram maps customers purchasing products across their histories, not individual shopping baskets. Ensure you're pointing to the same SQL database as the main app.

### 5. Milvus (optional lexical vector search)

```bash
python -m pip install 'pymilvus[milvus-lite]>=2.5,<3'
```

Set `MILVUS_URI=./data/milvus.db` in `.env`, then run:

```bash
python -m pipeline.build_milvus
```

The `/api/ask` endpoint uses the Milvus collection when accessible and otherwise falls back to TF-IDF. The vectorization technique is **hashed lexical n-grams, not a semantic transformer embedding model**. For true semantic RAG, extend the adapter with a local embedding model and evaluate retrieval quality. Milvus and the optional external adapters are provided as starting points and require integration testing in your environment.

### 6. Ollama local generation (optional)

Install [Ollama](https://ollama.com/), pull a locally available model, and start Ollama. For example:

```bash
ollama pull llama3.1:8b
```

Add to `.env`:

```env
OLLAMA_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1:8b
```

Restart FastAPI. Q&A remains extractive if the Ollama server is unavailable. Ollama is not installed or needed by default. Running Ollama within Docker networks may require adjusting the URL to your host gateway.

### 7. BI, AWS S3, and Snowflake exports (optional)

```bash
python -m pipeline.export_warehouse --target csv
```

This produces `data/warehouse_daily_category.csv`, which can be imported into **Excel, Power BI, or Tableau**. For S3, install `boto3`, configure normal AWS credentials and `AWS_S3_BUCKET`, and use `--target s3`. For Snowflake, install `snowflake-connector-python`, configure the `SNOWFLAKE_*` environment variables, and use `--target snowflake`. Those remote exports have **not** been exercised against live accounts and are not required for the app.

## Project file layout

```text
retail-intelligence-platform/
├── api/
│   ├── main.py                  # REST endpoints and access checks
│   ├── database.py              # SQLAlchemy session/engine
│   ├── models.py                # customer, product, order, event tables
│   ├── analytics.py             # KPI contracts and segmentation
│   ├── forecast.py              # time-split ML model
│   ├── rag.py                   # document retrieval and optional Ollama
│   ├── schemas.py, security.py
├── dashboard/app.py             # Streamlit user interface
├── pipeline/
│   ├── generate_data.py         # deterministic synthetic CSVs
│   ├── bootstrap.py             # transaction-safe CSV import
│   ├── build_milvus.py          # optional vector index
│   ├── sync_graph.py            # optional Neo4j graph sync
│   └── export_warehouse.py      # CSV/S3/Snowflake export
├── integrations/                # Redis / MongoDB / Neo4j / Milvus
├── data/                        # 3 synthetic source CSV files
├── docs/knowledge/              # policies / KPI / forecast definitions
├── docs/                        # architecture, status, portfolio guide
├── tests/                       # deterministic offline pytest suite
├── sql/                         # example queries and DBA roles
├── .github/workflows/ci.yml     # automated tests
├── .env.example, requirements*.txt
├── Dockerfile, compose.yaml
└── README.md
```

## Known limitations and next steps

- The included data is entirely synthetic and products/orders are simplified (one product per order).
- There is no full production RBAC, identity login, TLS, rate limiting, privacy filtering, secure secrets manager or data governance framework.
- The optional integrations require actual credentials/dependencies/services; no claim is made that they are deployed or fully validated.
- The retrieval baseline is lexical rather than deep semantic embedding; factual correctness depends on the source docs.
- The forecast is a demonstration, not calibrated uncertainty or proven future performance; the one-step backtest is not a recursive multi-step validation.
- ML monitoring, CI deployment, dataset contracts for real data, drift tests and a production event outbox remain future iterations.

See [`docs/validation_report.md`](docs/validation_report.md), [`docs/data_dictionary.md`](docs/data_dictionary.md) and [`docs/model_card.md`](docs/model_card.md) for exact test coverage, columns and ML methodology.

Read [`docs/portfolio_guide.md`](docs/portfolio_guide.md) to understand and describe the work accurately in a resume or interview. Always run the repo, review the code and be prepared to explain the assumptions before claiming it as your own project.

## Reference documentation

- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://docs.streamlit.io/)
- [Docker Compose](https://docs.docker.com/compose/)
