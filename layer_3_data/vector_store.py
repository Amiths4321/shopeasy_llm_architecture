# layer_3_data/vector_store.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Data Layer: Vector Store
#
# Architecture concept taught here:
#   - RAG pattern: how documents are stored as vectors
#   - Semantic search: find by meaning not keyword
#   - Physical decision: Pinecone / Weaviate in production
#
# We simulate a vector DB using TF-IDF style scoring
# In production: replace VectorStore with Pinecone client
# ══════════════════════════════════════════════════════

import math
from config.settings import KNOWLEDGE_BASE


class VectorStore:
    """
    ARCHITECTURE ROLE: Semantic memory of the system.
    Stores your private knowledge as searchable vectors.

    Real-world equivalent: Pinecone, Weaviate, Chroma, pgvector

    How it works conceptually:
    1. Each document is converted to a vector (list of numbers)
       that represents its MEANING
    2. When a query comes in, it's also converted to a vector
    3. We find documents whose vectors are CLOSEST to the query
       This is "semantic search" — finds by meaning not exact words
    """

    def __init__(self):
        self._documents = []
        self._load_knowledge_base()

    def _load_knowledge_base(self):
        """Load ShopEasy's private knowledge into the store."""
        for doc in KNOWLEDGE_BASE:
            self._documents.append({
                "id":      doc["id"],
                "topic":   doc["topic"],
                "content": doc["content"],
                "tokens":  self._tokenize(doc["content"])
            })
        print(f"  [VectorStore] Loaded {len(self._documents)} documents")

    def _tokenize(self, text: str) -> set:
        """
        Simplified tokenization.
        In production: use an embedding model (text-embedding-3-small)
        to convert text → 1536-dimension float vector.
        We use word overlap as a proxy for semantic similarity.
        """
        words = text.lower().split()
        # Remove common stop words
        stop_words = {"a", "an", "the", "is", "in", "of", "to", "and",
                      "or", "for", "be", "can", "are", "will", "you"}
        return {w.strip(".,?!") for w in words if w not in stop_words}

    def _similarity_score(self, query_tokens: set, doc_tokens: set) -> float:
        """
        Cosine similarity (simplified).
        In production: dot product of embedding vectors.

        Score = overlap / total unique words
        Range: 0.0 (no match) to 1.0 (perfect match)
        """
        if not query_tokens or not doc_tokens:
            return 0.0
        intersection = query_tokens & doc_tokens
        union = query_tokens | doc_tokens
        return len(intersection) / len(union)

    # ── MAIN SEARCH METHOD ───────────────────────────────
    def search(self, query: str, top_k: int = 2) -> list:
        """
        Architecture concept: SEMANTIC SEARCH
        Find the most relevant documents for a query.

        In production:
        1. Send query to embedding API → get vector
        2. Query Pinecone with that vector
        3. Pinecone returns top-k nearest document vectors
        """
        query_tokens = self._tokenize(query)
        scored = []

        for doc in self._documents:
            score = self._similarity_score(query_tokens, doc["tokens"])
            scored.append({
                "id":      doc["id"],
                "topic":   doc["topic"],
                "content": doc["content"],
                "score":   round(score, 3)
            })

        # Sort by score descending, return top_k
        scored.sort(key=lambda x: x["score"], reverse=True)
        results = [r for r in scored[:top_k] if r["score"] > 0]

        print(f"  [VectorStore] 🔍 Found {len(results)} relevant docs "
              f"(top score: {results[0]['score'] if results else 0})")
        return results

    def add_document(self, doc_id: str, topic: str, content: str):
        """Add new knowledge to the store at runtime."""
        self._documents.append({
            "id":      doc_id,
            "topic":   topic,
            "content": content,
            "tokens":  self._tokenize(content)
        })
        print(f"  [VectorStore] ➕ Added document: {doc_id}")
