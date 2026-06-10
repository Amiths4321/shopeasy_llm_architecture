# layer_4_output/guardrails_output.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Output Layer: Output Guardrails
#
# Architecture concept taught here:
#   - NFR: Output safety (LLM can still generate bad content)
#   - Hallucination detection (basic confidence signals)
#   - Escalation logic: when to give up and call a human
# ══════════════════════════════════════════════════════

from config.settings import MIN_CONFIDENCE


class OutputGuardrails:
    """
    ARCHITECTURE ROLE: Last check before response reaches user.
    Even after guardrails on input, the LLM can still produce:
    - Uncertain / hedged answers  → escalate
    - Harmful content             → block
    - Hallucination signals       → flag

    Real-world equivalent: AWS Bedrock output filtering
    """

    # Phrases that signal the LLM is uncertain / hallucinating
    UNCERTAINTY_SIGNALS = [
        "i'm not sure",
        "i don't know",
        "i cannot confirm",
        "i don't have",
        "i'm unable to",
        "as an ai",
        "i cannot provide",
        "you may want to check",
    ]

    # Phrases that should never appear in output
    BLOCKED_OUTPUT_PATTERNS = [
        "password is",
        "credit card number",
        "your aadhaar",
    ]

    # ── 1. SAFETY CHECK ON OUTPUT ────────────────────────
    def check_output_safety(self, response: str) -> dict:
        """Block responses that accidentally leak sensitive info."""
        response_lower = response.lower()
        for pattern in self.BLOCKED_OUTPUT_PATTERNS:
            if pattern in response_lower:
                return {
                    "safe": False,
                    "reason": f"Output contains sensitive pattern: '{pattern}'"
                }
        return {"safe": True}

    # ── 2. CONFIDENCE ESTIMATION ─────────────────────────
    def estimate_confidence(self, response: str, rag_covered: bool) -> float:
        """
        Architecture concept: HALLUCINATION DETECTION
        Estimate how confident the LLM answer is.

        Signals of LOW confidence:
        - LLM uses uncertainty language
        - RAG found no relevant documents (rag_covered=False)

        In production: use a dedicated classifier or
        LLM-as-judge to score factual accuracy.
        """
        response_lower = response.lower()
        confidence     = 1.0

        # Penalise for each uncertainty signal found
        for signal in self.UNCERTAINTY_SIGNALS:
            if signal in response_lower:
                confidence -= 0.25

        # Penalise if RAG had no coverage (LLM is guessing)
        if not rag_covered:
            confidence -= 0.3

        return max(0.0, round(confidence, 2))

    # ── 3. ESCALATION DECISION ───────────────────────────
    def should_escalate(self, confidence: float) -> bool:
        """
        Architecture concept: HUMAN-IN-THE-LOOP
        If AI is not confident enough, hand off to human.
        Threshold set in config (NFR: accuracy vs cost trade-off).
        """
        return confidence < MIN_CONFIDENCE

    # ── FULL OUTPUT PIPELINE ─────────────────────────────
    def process(self, response: str, rag_covered: bool) -> dict:
        print("\n[LAYER 4 — OUTPUT GUARDRAILS]")

        safety = self.check_output_safety(response)
        if not safety["safe"]:
            print(f"  [Guardrails-Out] ❌ Blocked: {safety['reason']}")
            return {
                "success":    False,
                "response":   "I can't provide that information. Please contact support.",
                "confidence": 0.0,
                "escalate":   True
            }

        confidence = self.estimate_confidence(response, rag_covered)
        escalate   = self.should_escalate(confidence)

        status = "✅" if confidence >= MIN_CONFIDENCE else "⚠️ "
        print(f"  [Guardrails-Out] {status} Confidence: {confidence} "
              f"(threshold: {MIN_CONFIDENCE}) | Escalate: {escalate}")

        return {
            "success":    True,
            "response":   response,
            "confidence": confidence,
            "escalate":   escalate
        }
