"""OPTIONAL Milvus lexical-vector search. This is hashed bag-of-words, not
semantic transformer embeddings. Run `python -m pipeline.build_milvus` first.
"""
import os
from sklearn.feature_extraction.text import HashingVectorizer

COLLECTION = "retail_knowledge_chunks"
FEATURES = 384


def vectors(texts):
    model = HashingVectorizer(n_features=FEATURES, ngram_range=(1, 2),
                              alternate_sign=False, norm="l2", stop_words="english")
    return model.transform(texts).toarray().astype("float32").tolist()


def build_index(chunks):
    uri = os.getenv("MILVUS_URI", "").strip()
    if not uri:
        raise RuntimeError("MILVUS_URI has not been configured")
    from pymilvus import MilvusClient
    client = MilvusClient(uri=uri)
    if client.has_collection(COLLECTION):
        client.drop_collection(COLLECTION)  # rebuilds only our own collection
    client.create_collection(collection_name=COLLECTION, dimension=FEATURES,
                             metric_type="COSINE", auto_id=False, id_type="int")
    embeddings = vectors([chunk.text for chunk in chunks])
    rows = [{"id": idx, "vector": embedding, "source": chunk.source, "text": chunk.text}
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings))]
    if rows:
        client.insert(collection_name=COLLECTION, data=rows)
    return {"indexed_chunks": len(rows), "collection": COLLECTION}


def search_milvus(question: str, top_k: int = 3):
    uri = os.getenv("MILVUS_URI", "").strip()
    if not uri:
        return None
    try:
        from pymilvus import MilvusClient
        client = MilvusClient(uri=uri)
        found = client.search(collection_name=COLLECTION, data=vectors([question]),
                              limit=top_k, output_fields=["source", "text"])
        return [{"source": hit["entity"]["source"], "text": hit["entity"]["text"],
                 "score": round(float(hit["distance"]), 4)}
                for hit in found[0] if float(hit["distance"]) >= .035]
    except Exception:
        return None
