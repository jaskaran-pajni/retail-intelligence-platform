# GitHub, resume and interview guide

## Project title

**Retail Intelligence Platform — Data Engineering, ML Forecasting & RAG Analytics**

## One-paragraph project description

Built a synthetic-data retail intelligence platform combining transactional SQL data ingestion, Python-based analytics, a time-series forecasting baseline, a FastAPI service, and an interactive Streamlit dashboard. Added a citation-first document question-answering system that works offline and supports optional local LLM generation. Implemented idempotent imports, API validation, automated tests, and containerized PostgreSQL deployment. Optional adapters demonstrate where Redis, MongoDB, Neo4j, Milvus, AWS S3, and Snowflake can fit, but should not be claimed as production-tested unless individually verified.

## Resume bullets (use only after running and understanding it)

- Built an end-to-end retail analytics platform with **FastAPI, SQLAlchemy, PostgreSQL/SQLite, Pandas and Streamlit**, covering ETL, REST analytics APIs and interactive KPI visualizations.
- Implemented transaction-safe, idempotent data ingestion and tests for revenue reconciliation, error handling, role-gated API operations and replay-safe event writes.
- Trained a time-aware random forest daily-revenue forecasting model, evaluated it on a 30-day chronological holdout and benchmarked against a seasonal naive forecast.
- Developed document retrieval with source excerpts and optional local Ollama generation; added opt-in service adapters for vector search, NoSQL logs, cache, graph relationships and warehouse exports.

## Interview talking points

**Why these technologies?** SQL is the transactional source of truth; Pandas turns order rows into actionable metrics; FastAPI exposes reusable functionality; Streamlit builds the visualization layer. Separate adapters let future components be added without making the local demo hard to run.

**Where is ACID?** SQLite/PostgreSQL transactions protect SQL imports, and primary-key constraints prevent duplicate IDs. External MongoDB writes are not part of that SQL transaction. In production I would use an outbox queue and retry processing to guarantee eventual delivery.

**Is the RAG semantic?** The default retriever is TF-IDF lexical retrieval and returns scored source excerpts. The optional Milvus adapter uses hashed lexical vectors, not deep semantic embeddings. Ollama can produce grounded natural-language summaries from retrieved context. Adding domain embedding models and retrieval evaluation is future work.

**How did you avoid data leakage?** Forecast backtesting reserves the final 30 calendar days. Training rows only use lagged observations to form features. The displayed future forecast is recursive, so the one-step error estimate is not a claimed multi-step confidence interval.

**Can this model be used for real businesses?** No, not without real validated data, stronger model comparison and rolling backtests, privacy/security review, observability, and stakeholder sign-off. The included data and policies are explicitly fictional.
