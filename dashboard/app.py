"""Streamlit user interface. Talks ONLY to the FastAPI server."""
import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Retail Intelligence | AI Analytics", page_icon="📈", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown("""<style>
.block-container {padding-top: 2rem; max-width: 1300px;}
div[data-testid="stMetric"] {background: #f2f7fb; border: 1px solid #d8e2ed; border-radius: 12px; padding: 15px;}
[data-testid="stSidebar"] {border-right: 1px solid #e2e8f0;}
</style>""", unsafe_allow_html=True)

# Cloud deployments configure API_BASE_URL via Streamlit secrets (root-level values
# become environment variables). When configured, do not let public visitors
# redirect this server to arbitrary URLs through a text input.
HOSTED_API = os.getenv("API_BASE_URL", "").strip()
DEFAULT_API = (HOSTED_API or "http://127.0.0.1:8000").rstrip("/")


@st.cache_data(ttl=45, show_spinner=False)
def api_get(root: str, path: str, params: dict | None = None):
    response = requests.get(root + path, params=params, timeout=35)
    response.raise_for_status()
    return response.json()


def api_post(root: str, path: str, payload: dict):
    response = requests.post(root + path, json=payload, timeout=55)
    response.raise_for_status()
    return response.json()


def money(value):
    return f"${value:,.2f}"


with st.sidebar:
    st.markdown("## 📈 Retail Intelligence")
    st.caption("End-to-end Python · SQL · ML · RAG")
    st.info("**DEMO DATA ONLY** — all customers, purchases and policies are fictional.")
    if HOSTED_API:
        api_url = DEFAULT_API
        st.caption("Connected to hosted FastAPI backend")
    else:
        api_url = st.text_input("API URL", DEFAULT_API, help="Local: http://127.0.0.1:8000")
    window = st.selectbox("Reporting period", [30, 90, 180, 365, 10000], index=2,
                          format_func=lambda d: "All history" if d == 10000 else f"Last {d} days")
    st.caption("Periods end at the latest date in the dataset, not today's date.")
    if st.button("Refresh data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.markdown("---")
    st.markdown("**What this demonstrates**")
    st.caption("FastAPI • SQLAlchemy • Pandas • Plotly • Time-series ML • Retrieval Q&A")

st.title("Retail Intelligence Platform")
st.caption("Decision-ready retail analytics, transparent forecasting, and knowledge-base Q&A")
try:
    health = api_get(api_url, "/health")
except (requests.RequestException, ValueError) as error:
    st.error("Cannot connect to the FastAPI backend. Start the API, then refresh this page.")
    st.code("python -m pipeline.bootstrap\nuvicorn api.main:app --reload")
    st.caption(str(error))
    st.stop()

if health.get("orders_loaded", 0) == 0:
    st.warning("Database is empty. In your terminal run: `python -m pipeline.bootstrap` then refresh.")
    st.stop()

params = {"days": window}
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Executive dashboard", "Forecast & statistics", "Ask the knowledge base",
    "Customer & product insights", "Project architecture"])

with tab1:
    try:
        kpi = api_get(api_url, "/api/overview", params)
        trend = api_get(api_url, "/api/trends", {**params, "granularity": "month" if window > 90 else "day"})
        categories = api_get(api_url, "/api/categories", params)
        regions = api_get(api_url, "/api/regions", params)
        channels = api_get(api_url, "/api/channels", params)
    except (requests.RequestException, ValueError) as error:
        st.error(f"Unable to load dashboard: {error}")
        st.stop()
    st.caption(f"Data through {kpi['data_as_of']} • Values in Canadian dollars (CAD) • Returns/cancellations excluded from revenue")
    a, b, c, d = st.columns(4)
    a.metric("Recognized revenue", money(kpi["revenue"]))
    b.metric("Gross profit", money(kpi["gross_profit"]))
    c.metric("Eligible orders", f"{kpi['orders']:,}")
    d.metric("Average order value", money(kpi["aov"]))
    e, f, g, h = st.columns(4)
    e.metric("Gross margin", f"{kpi['gross_margin_pct']:.1f}%")
    f.metric("Return rate", f"{kpi['return_rate_pct']:.1f}%")
    g.metric("Active customers", f"{kpi['active_customers']:,}")
    h.metric("Units sold", f"{kpi['units_sold']:,}")
    if trend:
        tdf = pd.DataFrame(trend)
        fig = px.area(tdf, x="period", y="revenue", title="Recognized sales over time", markers=True,
                      labels={"period": "Period", "revenue": "Revenue (CAD)"})
        fig.update_layout(margin=dict(l=15, r=15, t=60, b=15), height=345)
        st.plotly_chart(fig, use_container_width=True)
    left, right = st.columns(2)
    with left:
        if categories:
            fig = px.bar(pd.DataFrame(categories).sort_values("revenue"), x="revenue", y="category",
                         orientation="h", title="Revenue by product category",
                         labels={"revenue": "Revenue (CAD)", "category": ""})
            fig.update_layout(height=340)
            st.plotly_chart(fig, use_container_width=True)
    with right:
        if regions:
            fig = px.bar(pd.DataFrame(regions).sort_values("revenue"), x="revenue", y="region",
                         orientation="h", title="Sales by region",
                         labels={"revenue": "Revenue (CAD)", "region": ""})
            fig.update_layout(height=340)
            st.plotly_chart(fig, use_container_width=True)
    if channels:
        df = pd.DataFrame(channels)
        fig = px.pie(df, names="channel", values="revenue", hole=.52, title="Sales channel mix")
        fig.update_layout(height=330)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Exploratory sales forecast")
    horizon = st.slider("Forecast horizon", min_value=7, max_value=30, value=14, step=1)
    with st.spinner("Training time-aware regression model..."):
        try:
            forecast = api_get(api_url, "/api/forecast", {"horizon": horizon})
            stats = api_get(api_url, "/api/statistics", params)
        except (requests.RequestException, ValueError) as error:
            st.error(str(error))
            forecast, stats = {"available": False}, {}
    if forecast.get("available"):
        st.caption(forecast["caution"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Model holdout MAE", money(forecast["backtest_mae"]))
        c2.metric("Naive holdout MAE", money(forecast["naive_backtest_mae"]))
        c3.metric("Model beat baseline?", "Yes" if forecast["beats_naive_baseline"] else "No")
        history = pd.DataFrame(forecast["history"])
        future = pd.DataFrame(forecast["forecast"])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=history["date"], y=history["revenue"], mode="lines+markers", name="History"))
        fig.add_trace(go.Scatter(x=future["date"], y=future["revenue"], mode="lines+markers", name="Forecast", line=dict(dash="dash")))
        fig.update_layout(title="Daily revenue: observed vs model forecast", xaxis_title="Date",
                          yaxis_title="Revenue (CAD)", height=415)
        st.plotly_chart(fig, use_container_width=True)
        with st.expander("See forecast rows"):
            st.dataframe(future, hide_index=True, use_container_width=True)
    else:
        st.info(forecast.get("reason", "Forecast unavailable"))
    if stats:
        st.subheader("Descriptive statistics")
        st.dataframe(pd.DataFrame([stats]).rename(columns={
            "days_observed": "Observed days", "average_daily_revenue": "Average daily revenue (CAD)",
            "daily_revenue_std": "Daily revenue std. dev. (CAD)",
            "weekend_daily_mean": "Weekend daily mean (CAD)",
            "weekday_daily_mean": "Weekday daily mean (CAD)"}), hide_index=True, use_container_width=True)

with tab3:
    st.subheader("Ask the project knowledge base")
    st.markdown("Ask about the fictional retailer's policies, KPI definitions, merchandising, or forecast methodology. Answers show the supporting document excerpts.")
    suggestions = ["How is return rate calculated?", "What is the return policy?",
                   "How is the forecasting model evaluated?", "What do customer segments mean?"]
    choice = st.selectbox("Example question", ["Type my own"] + suggestions)
    default_question = "" if choice == "Type my own" else choice
    with st.form("qa_form"):
        question = st.text_area("Your question", value=default_question, height=85, max_chars=1000)
        submitted = st.form_submit_button("Search knowledge base", type="primary")
    if submitted:
        if len(question.strip()) < 3:
            st.warning("Enter a question with at least 3 characters.")
        else:
            with st.spinner("Finding evidence..."):
                try:
                    answer = api_post(api_url, "/api/ask", {"question": question.strip(), "top_k": 3})
                    st.success("Answer" if answer["mode"] == "ollama" else "Retrieved evidence")
                    st.write(answer["answer"])
                    st.caption("Mode: " + answer["mode"] + " • Optional Ollama is used only if configured.")
                    if answer["sources"]:
                        with st.expander("Evidence and source relevance scores", expanded=True):
                            for item in answer["sources"]:
                                st.markdown(f"**{item['source']}** · relevance {item['score']:.3f}")
                                st.caption(item["text"])
                except (requests.RequestException, ValueError) as error:
                    st.error(f"Question answering failed: {error}")

with tab4:
    st.subheader("Customer segments")
    try:
        segments = api_get(api_url, "/api/segments", {"days": max(365, window)})
        products = api_get(api_url, "/api/products", {**params, "limit": 20})
    except (requests.RequestException, ValueError) as error:
        st.error(str(error))
        segments, products = [], []
    if segments:
        sdf = pd.DataFrame(segments)
        col1, col2 = st.columns([1, 1])
        with col1:
            st.dataframe(sdf, hide_index=True, use_container_width=True)
        with col2:
            fig = px.bar(sdf, x="segment", y="customers", title="Customers by segment")
            st.plotly_chart(fig, use_container_width=True)
    st.caption("Segments use explicit RFM-like thresholds; they are not generated by clustering.")
    st.subheader("Best-selling products")
    if products:
        st.dataframe(pd.DataFrame(products), hide_index=True, use_container_width=True)
    st.subheader("Products frequently purchased by the same customers")
    product_options = {"P001": "Wireless Headphones", "P002": "Bluetooth Speaker", "P003": "Mechanical Keyboard",
                       "P011": "Yoga Mat", "P016": "Notebook Set"}
    selected = st.selectbox("Choose product", list(product_options), format_func=lambda p: product_options[p])
    if st.button("Find related products"):
        try:
            recs = api_get(api_url, f"/api/recommendations/{selected}")
            st.caption(f"Method: {recs['method']} • same customer across orders, not necessarily same basket")
            st.dataframe(pd.DataFrame(recs["results"]), hide_index=True, use_container_width=True)
        except (requests.RequestException, ValueError) as error:
            st.error(str(error))

with tab5:
    st.subheader("How this project is built")
    st.code("""Synthetic CSV → Validation & idempotent ingest → SQLite / PostgreSQL
                                                   ↓
Streamlit dashboard ← REST API (FastAPI) ← Pandas analytics & ML
                                                   ↓
                               Markdown documents → TF-IDF RAG
                                                   ↓
                     Optional: Ollama / Redis / MongoDB / Neo4j / Milvus""", language="text")
    st.markdown("**Default run:** all metrics, charts, forecasting, knowledge Q&A, and SQL co-purchase work offline with no accounts or API keys.")
    st.markdown("**Advanced integrations:** PostgreSQL via Docker Compose; optional Redis cache, MongoDB event mirror, Neo4j graph, Milvus Lite/remote vector store, Ollama generation, S3 and Snowflake export. See README for opt-in setup.")
    st.markdown("**Data provenance:** The included sample was generated in Python and is fictional; no actual company, customer or transaction is represented.")
    st.markdown("Explore the interactive FastAPI API documentation at `" + api_url + "/docs`.")
