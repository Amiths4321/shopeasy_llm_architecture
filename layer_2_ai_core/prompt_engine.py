# layer_2_ai_core/prompt_engine.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — AI Core: Prompt Engine
#
# Architecture concept taught here:
#   - Prompt engineering as a core architecture concern
#   - System prompt design: sets the LLM's behaviour
#   - Context assembly: history + RAG + user query
#   - Token management: don't exceed context window
# ══════════════════════════════════════════════════════


class PromptEngine:
    """
    ARCHITECTURE ROLE: Builds the exact input sent to the LLM.
    This is one of the most critical design decisions —
    how you prompt the LLM determines the quality of answers.

    A poorly designed prompt = hallucinations, wrong tone,
    ignoring your knowledge base, unsafe outputs.
    """

    # ── SYSTEM PROMPT ────────────────────────────────────
    # This is sent with EVERY request. It defines:
    # - Who the LLM is (persona)
    # - What it can and cannot do (constraints)
    # - How it should behave (tone, format)
    SYSTEM_PROMPT = """You are ShopEasy's AI customer support assistant.
ShopEasy is an Indian e-commerce platform.

YOUR RULES (follow strictly):
1. Answer ONLY using the provided knowledge sources below
2. If the answer is not in the knowledge sources, say:
   "I don't have that specific information. Let me connect you to our support team."
3. Be concise, friendly, and professional
4. Always respond in the same language the user writes in
5. Never make up order numbers, dates, or amounts
6. For urgent issues (missing orders, payment failures), suggest calling 1800-123-4567

FORMAT: Keep answers under 100 words unless detail is essential."""

    def build_prompt_messages(
        self,
        query:       str,
        rag_context: str,
        history:     list,
        intent:      str
    ) -> tuple:
        """
        Architecture concept: CONTEXT ASSEMBLY
        Builds the complete message list for the LLM API call.

        Returns: (system_prompt, messages_list)

        The messages structure mirrors Anthropic's API format:
        [
          {"role": "user",      "content": "previous question"},
          {"role": "assistant", "content": "previous answer"},
          {"role": "user",      "content": "current question with RAG context"}
        ]
        """
        print("\n[LAYER 2 — PROMPT ENGINE]")

        # ── Inject RAG context into the current user message ──
        # This is the RAG "injection" step — grounding the query
        user_message_with_context = (
            f"KNOWLEDGE SOURCES (use these to answer):\n"
            f"{'='*50}\n"
            f"{rag_context}\n"
            f"{'='*50}\n\n"
            f"USER QUESTION (intent: {intent}):\n"
            f"{query}"
        )

        # ── Build full message list (history + current) ────────
        # History gives the LLM memory of the conversation
        messages = []

        if history:
            messages.extend(history)
            print(f"  [Prompt] 📜 Added {len(history)//2} history turns")

        messages.append({
            "role":    "user",
            "content": user_message_with_context
        })

        # Estimate token count (rough: 1 token ≈ 4 chars)
        total_chars  = sum(len(m["content"]) for m in messages)
        approx_tokens = total_chars // 4
        print(f"  [Prompt] ✅ Built prompt (~{approx_tokens} tokens, {len(messages)} messages)")

        return self.SYSTEM_PROMPT, messages
