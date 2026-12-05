"""Optional Neo4j graph for co-purchase exploration; built from SQL order facts."""
import os
from collections import defaultdict


def graph_ready() -> bool:
    return bool(os.getenv("NEO4J_URI") and os.getenv("NEO4J_PASSWORD"))


def sync_graph(df) -> dict:
    if not graph_ready():
        raise RuntimeError("Configure NEO4J_URI, NEO4J_USER and NEO4J_PASSWORD")
    from neo4j import GraphDatabase
    driver = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]))
    valid = df[df["status"].isin(["completed", "shipped"])]
    rows = valid[["customer_id", "product_id", "name", "category"]].drop_duplicates().to_dict("records")
    with driver:
        driver.verify_connectivity()
        with driver.session() as session:
            session.run("CREATE CONSTRAINT customer_id_unique IF NOT EXISTS FOR (c:Customer) REQUIRE c.id IS UNIQUE").consume()
            session.run("CREATE CONSTRAINT product_id_unique IF NOT EXISTS FOR (p:Product) REQUIRE p.id IS UNIQUE").consume()
            session.run("""UNWIND $items AS row
                        MERGE (c:Customer {id: row.customer_id})
                        MERGE (p:Product {id: row.product_id})
                        SET p.name=row.name, p.category=row.category
                        MERGE (c)-[:PURCHASED]->(p)""", items=rows).consume()
    return {"relationships_synced": len(rows)}


def graph_complements(product_id: str, limit: int = 5) -> list[dict] | None:
    if not graph_ready():
        return None
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]))
        with driver:
            with driver.session() as session:
                records = session.run("""MATCH (c:Customer)-[:PURCHASED]->(:Product {id:$product_id})
                    MATCH (c)-[:PURCHASED]->(other:Product)
                    WHERE other.id <> $product_id
                    RETURN other.id AS product_id, other.name AS name, count(DISTINCT c) AS shared_customers
                    ORDER BY shared_customers DESC LIMIT $limit""", product_id=product_id, limit=limit)
                return [dict(row) for row in records]
    except Exception:
        return None
