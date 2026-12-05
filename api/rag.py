"""Citation-first retrieval-augmented Q&A over local Markdown documents.

Default is a working lexical TF-IDF retriever; Ollama is strictly optional.
Claims not supported by retrieved snippets are not generated in offline mode.
"""
from dataclasses import dataclass
from functools import lru_cache
import os
from pathlib import Path
import re
from typing import Iterable
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE = ROOT / "docs" / "knowledge"


@dataclass
class Chunk:
    source: str
    text: str


def read_chunks(folder: Path = KNOWLEDGE) -> list[Chunk]:
    chunks: list[Chunk] = []
    for file in sorted(folder.glob("*.md")):
        body = file.read_text(encoding="utf-8")
        # Split on headings and paragraphs; keep sufficient context to answer questions.
        parts = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
        for paragraph in parts:
            if len(paragraph) >= 30:
                chunks.append(Chunk(source=file.name, text=paragraph[:1400]))
    return chunks


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([c.text for c in chunks]) if chunks else None

    def search(self, question: str, top_k: int = 3) -> list[dict]:
        if self.matrix is None:
            return []
        query = self.vectorizer.transform([question])
        scores = cosine_similarity(query, self.matrix)[0]
        ranked = scores.argsort()[::-1][:top_k]
        return [{"source": self.chunks[int(i)].source, "text": self.chunks[int(i)].text,
                 "score": round(float(scores[int(i)]), 4)}
                for i in ranked if scores[int(i)] >= .035]


@lru_cache(maxsize=1)
def get_retriever():
    return Retriever(read_chunks())


def query_ollama(question: str, evidence: list[dict]) -> str | None:
    url = os.getenv("OLLAMA_URL", "").strip().rstrip("/")
    if not url or not evidence:
        return None
    prompt = ("You answer questions about a retail analytics demo. Answer ONLY with information "
              "explicitly found in CONTEXT. If context is insufficient, say 'I cannot verify that "
              "from the project knowledge base.' Cite source filenames in square brackets. "
              "Never invent metrics, sources, or URLs.\n\nCONTEXT:\n"
              + "\n\n".join(f"[{c['source']}] {c['text']}" for c in evidence)
              + f"\n\nQUESTION: {question}\nANSWER:")
    try:
        reply = requests.post(f"{url}/api/generate", json={"model": os.getenv("OLLAMA_MODEL", "llama3.1:8b"),
                             "prompt": prompt, "stream": False}, timeout=45)
        reply.raise_for_status()
        return str(reply.json()["response"]).strip()
    except (requests.RequestException, KeyError, ValueError):
        return None


def ask(question: str, top_k: int = 3) -> dict:
    retriever = get_retriever()
    from integrations.milvus_store import search_milvus
    evidence = search_milvus(question, top_k)
    if evidence is None:
        evidence = retriever.search(question, top_k)
    if not evidence:
        return {"answer": "I couldn't find enough relevant information in the knowledge base.",
                "mode": "no_match", "sources": []}
    generated = query_ollama(question, evidence)
    if generated:
        return {"answer": generated, "mode": "ollama", "sources": evidence}
    excerpts = "\n\n".join(f"[{e['source']}] {e['text']}" for e in evidence)
    return {"answer": "Relevant evidence from project documents:\n\n" + excerpts,
            "mode": "extractive", "sources": evidence}
