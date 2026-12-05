"""Build OPTIONAL Milvus Lite/remote vector search index from local docs."""
from api.rag import read_chunks
from integrations.milvus_store import build_index

if __name__ == "__main__":
    print(build_index(read_chunks()))
