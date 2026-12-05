"""One-time optional sync from SQL into Neo4j."""
from api.database import session_factory
from api.analytics import orders_frame
from integrations.graph import sync_graph

if __name__ == "__main__":
    with session_factory()() as db:
        print(sync_graph(orders_frame(db)))
