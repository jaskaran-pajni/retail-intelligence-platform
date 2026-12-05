"""Export aggregated daily sales: local CSV, optional AWS S3, optional Snowflake.

The Snowflake connector uses credential environment variables; no secrets are embedded.
"""
import argparse
import os
from pathlib import Path
import pandas as pd
from api.analytics import orders_frame
from api.database import session_factory


def daily_category_facts():
    with session_factory()() as db:
        df = orders_frame(db)
    if df.empty:
        return pd.DataFrame(columns=["day", "category", "revenue_cad", "order_count", "gross_profit_cad"])
    df = df[df["status"].isin(["completed", "shipped"])].copy()
    df["day"] = df["order_date"].dt.date.astype(str)
    grouped = df.groupby(["day", "category"], as_index=False).agg(
        revenue_cad=("revenue", "sum"), order_count=("order_id", "count"),
        gross_profit_cad=("margin", "sum"))
    return grouped.round({"revenue_cad": 2, "gross_profit_cad": 2})


def export_csv(frame: pd.DataFrame, output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def export_s3(frame: pd.DataFrame, key: str):
    import boto3
    bucket = os.environ["AWS_S3_BUCKET"]
    boto3.client("s3").put_object(Bucket=bucket, Key=key, Body=frame.to_csv(index=False).encode("utf-8"),
                                   ContentType="text/csv")
    return f"s3://{bucket}/{key}"


def export_snowflake(frame: pd.DataFrame):
    import snowflake.connector
    con = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"], user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"], warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"], schema=os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC"))
    with con:
        cursor = con.cursor()
        try:
            cursor.execute("""CREATE TABLE IF NOT EXISTS RETAIL_DAILY_CATEGORY (
                DAY DATE, CATEGORY VARCHAR(80), REVENUE_CAD FLOAT,
                ORDER_COUNT INTEGER, GROSS_PROFIT_CAD FLOAT)""")
            cursor.execute("DELETE FROM RETAIL_DAILY_CATEGORY")
            rows = [tuple(r) for r in frame.itertuples(index=False, name=None)]
            if rows:
                cursor.executemany("INSERT INTO RETAIL_DAILY_CATEGORY VALUES (%s, %s, %s, %s, %s)", rows)
            con.commit()
        finally:
            cursor.close()
    return f"Exported {len(frame)} aggregated rows to RETAIL_DAILY_CATEGORY"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Optional data warehouse export")
    parser.add_argument("--target", choices=["csv", "s3", "snowflake"], default="csv")
    parser.add_argument("--output", default="data/warehouse_daily_category.csv")
    args = parser.parse_args()
    result = daily_category_facts()
    if args.target == "csv":
        print(export_csv(result, Path(args.output)))
    elif args.target == "s3":
        print(export_s3(result, "warehouse/daily_category.csv"))
    else:
        print(export_snowflake(result))
