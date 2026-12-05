# Deploy your Retail Intelligence Platform (no laptop required)

This project has **two running components**: FastAPI (`api.main:app`) and Streamlit (`dashboard/app.py`). Both must run in the cloud. The dashboard requests JSON from the API server. This deployment uses **Render** for FastAPI and **Streamlit Community Cloud** for the dashboard.

**Current deployment state:** This archive contains configuration, not a deployed app. You must create/authorize your own Render, GitHub, and Streamlit accounts and finish the steps below. No credentials are included.

## 0. Before you start

- Make sure you've extracted the **updated deployment-ready archive** (not the original archive). Confirm you can see `render.yaml`, `.python-version`, and `requirements-api.txt` beside `README.md`.
- Use a public GitHub repository if you want visitors to inspect the source. The demo CSVs contain **synthetic data only**; do not add any real data, `.env` files, API keys, or `.venv` to the repo.
- Always commit the inner `retail-intelligence-platform` folder *contents* as your repository root. If you upload its enclosing folder, specify the corresponding root directory at both hosting providers.

## 1. Put the code on GitHub

1. Sign in to https://github.com and select **New repository**.
2. Name it `retail-intelligence-platform`, choose **Public**, and create it **without** adding a README, license, or `.gitignore` (they're already included).
3. Open PowerShell in the extracted `retail-intelligence-platform` directory and run:

```powershell
git init
git add .
git commit -m "Prepare Retail Intelligence Platform for cloud deployment"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/retail-intelligence-platform.git
git push -u origin main
```

Replace `YOUR_GITHUB_USERNAME`. GitHub may ask you to authenticate. If `git remote add origin` reports a remote already exists, use `git remote -v` to inspect it and do **not** overwrite a different project by accident. If the repository already exists, add/commit/push the new deployment files to it rather than initializing a duplicate repository.

## 2. Deploy FastAPI to Render

1. Go to https://dashboard.render.com and sign in via GitHub.
2. **New + → Blueprint** → connect your repository → deploy the Blueprint in `render.yaml`. This sets up a Free Python web service.
3. The Blueprint sets build to `pip install -r requirements-api.txt` and startup to `python -m pipeline.bootstrap && uvicorn api.main:app --host 0.0.0.0 --port $PORT`.
4. Wait until service state is **Live**. Copy your actual backend URL, such as `https://retail-intelligence-api-abcd.onrender.com`.
5. Test `https://YOUR_ACTUAL_BACKEND.onrender.com/health`. You should receive a response resembling:

```json
{"status":"ok","orders_loaded":4200,"demo_data":true}
```

6. Optional: test `https://YOUR_ACTUAL_BACKEND.onrender.com/docs` for Swagger API docs.

**Important:** The Render service's `DATABASE_URL` uses temporary SQLite storage. The bootstrap command regenerates the same demo dataset when the service starts. As a result, the *demo analytics remain available across restarts*, but any newly written events or modifications to the database **will not be persistent**. Never use temporary SQLite for real business/customer data. For permanent updates, use a managed PostgreSQL database and an explicit persistence plan. Render's free PostgreSQL databases expire after 30 days, so do not treat one as permanently free.

**Python version:** `.python-version` requests Python 3.12. Render's default Python version can be newer and may be incompatible with all dependencies.

## 3. Deploy Streamlit dashboard

1. Go to https://share.streamlit.io, sign in with GitHub, and select **Create app**.
2. Choose your repo and the `main` branch. **Main file path:** `dashboard/app.py`.
3. Open **Advanced settings**. Select **Python 3.12**, then paste this in the **Secrets** field (substitute your real Render backend URL):

```toml
API_BASE_URL = "https://YOUR_ACTUAL_BACKEND.onrender.com"
```

**Do not add** `/health`, `/docs`, or a final `/` to the URL. The dashboard reads this setting automatically. It hides the editable API URL field on the public deployment.

4. Save settings and click **Deploy**.
5. Streamlit gives you a public link similar to `https://retail-intelligence-platform-xxxx.streamlit.app`. If app visibility is restricted, set it to public in **App settings**.
6. Open the link in a private/incognito browser window, check Overview and RAG, and **turn your laptop off** to confirm it is hosted independently.

## 4. Common errors

| Problem | Likely cause | Fix |
|---|---|---|
| Dashboard says `Cannot connect to the FastAPI backend` | Streamlit is still calling `http://127.0.0.1:8000` | Add/correct root-level `API_BASE_URL` in Streamlit Secrets, reboot/redeploy the app |
| Backend `/health` returns `orders_loaded: 0` | Demo data was not imported | Confirm the Render `startCommand` runs `python -m pipeline.bootstrap` **before** Uvicorn |
| Render deploy uses incompatible Python | Platform Python default changed | Keep `.python-version` in the repo root with `3.12` |
| Missing `pandas`/`sklearn` in Render | Package build failed or wrong service root | Use the Blueprint build command and inspect Render deployment logs |
| Streamlit secrets are incorrect | Wrong base URL or missing `https://` | Paste the exact Render hostname, no path |
| Dashboard works only after waiting | Render Free service slept | Free tier spins down after 15 minutes idle; paid service eliminates cold start |
| Changes/events disappear | SQLite on Render Free is ephemeral | Fine for a reproducible synthetic-data showcase, not permanent application data |
| Public dashboard leaks technical backend link | `/docs` is a public demo endpoint | This project uses fictional data only. Do not add secrets or private records |

## 5. Cloud access and security notes

- The dashboard's fixed API URL is configured server-side; public viewers cannot redirect it via sidebar text input.
- FastAPI GET endpoints are publicly readable. They expose **only the synthetic sample data** supplied here; do not import real records to this public demo.
- Event-write and admin endpoints require separate secret keys and are **disabled by default** when keys are not set.
- Streamlit's API calls are server-to-server; you do **not** need to disable CORS or expose localhost.
- Once deployed, you can close both local terminal windows and shut down your laptop; users will access the hosted services.

## Official references

- https://render.com/docs/deploy-fastapi
- https://render.com/docs/free
- https://render.com/docs/python-version
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/develop/concepts/connections/secrets-management
