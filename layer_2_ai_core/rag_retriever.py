# layer_2_ai_core/rag_retriever.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — AI Core: RAG Retriever
#
# Architecture concept taught here:
#   - RAG (Retrieval-Augmented Generation) pattern
#   - How private knowledge is injected into LLM context
#   - Why RAG is better than fine-tuning for dynamic data
#
# RAG in 3 steps:
#   1. EMBED   — convert query to vector (meaning)
#   2. SEARCH  — find relevant docs in vector DB
#   3. INJECT  — add retrieved docs into the LLM prompt
# ══════════════════════════════════════════════════════

from layer_3_data.vector_store import VectorStore


class RAGRetriever:
    """
    ARCHITECTURE ROLE: Bridges the vector store and the LLM.
    Finds relevant private knowledge and formats it
    for injection into the LLM prompt.

    Why RAG instead of just asking the LLM?
    - LLMs don't know YOUR company's policies
    - LLMs can hallucinate — RAG grounds answers in real docs
    - Easier to update than retraining the model
    """

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    # ── STEP 1+2: RETRIEVE ───────────────────────────────
    def retrieve(self, query: str, top_k: int = 2) -> list:
        """
        Search the vector store for relevant documents.
        Returns ranked list of matching knowledge chunks.
        """
        print("\n[LAYER 2 — RAG RETRIEVER]")
        results = self.vector_store.search(query, top_k=top_k)

        if not results:
            print(f"  [RAG] ⚠️  No relevant documents found")
        else:
            for r in results:
                print(f"  [RAG] 📄 Retrieved: [{r['topic']}] score={r['score']}")

        return results

    # ── STEP 3: FORMAT CONTEXT FOR PROMPT ────────────────
    def format_context(self, retrieved_docs: list) -> str:
        """
        Architecture concept: CONTEXT INJECTION
        Format retrieved documents into a string that gets
        added to the LLM prompt as grounding context.

        This is the key RAG step: the LLM is told
        "use only the information below to answer."
        This prevents hallucination.
        """
        if not retrieved_docs:
            return "No specific policy information found. Answer based on general knowledge."

        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(
                f"[Knowledge Source {i} — Topic: {doc['topic'].upper()}]\n"
                f"{doc['content']}"
            )

        return "\n\n".join(context_parts)

    # ── FULL RAG PIPELINE ────────────────────────────────
    def retrieve_and_format(self, query: str) -> dict:
        """
        Run the full RAG pipeline:
        query → search vector DB → format as context string
        """
        docs     = self.retrieve(query)
        context  = self.format_context(docs)
        coverage = len(docs) > 0

        return {
            "context":    context,
            "docs_found": len(docs),
            "covered":    coverage,   # False = LLM must guess / escalate
            "sources":    [d["topic"] for d in docs]
        }
