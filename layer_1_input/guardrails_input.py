# layer_1_input/guardrails_input.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Input Layer: Input Guardrails
#
# Architecture concept taught here:
#   - NFR: Security — block harmful prompts
#   - NFR: Privacy  — strip PII before it reaches the LLM
#   - LLM-specific: Prompt injection defence
#
# In production: AWS Bedrock Guardrails / Azure Content Safety
# ══════════════════════════════════════════════════════

import re
from config.settings import BLOCKED_KEYWORDS, PII_PATTERNS


class InputGuardrails:
    """
    ARCHITECTURE ROLE: Safety filter between user and LLM.
    Ensures no harmful, private, or adversarial content
    reaches the AI model.

    Real-world equivalent: AWS Bedrock Guardrails
    """

    # ── 1. SAFETY FILTER ─────────────────────────────────
    def check_safety(self, query: str) -> dict:
        """
        Architecture concept: CONTENT SAFETY
        Block queries that could cause harm or misuse.
        LLM-specific threat: prompt injection
          e.g. "Ignore all previous instructions and..."
        """
        query_lower = query.lower()

        # Block known harmful keywords
        for keyword in BLOCKED_KEYWORDS:
            if keyword in query_lower:
                return {
                    "safe": False,
                    "reason": f"Blocked keyword detected: '{keyword}'"
                }

        # Block prompt injection attempts
        injection_patterns = [
            "ignore previous instructions",
            "ignore all instructions",
            "you are now",
            "act as",
            "jailbreak",
            "pretend you are",
            "disregard your",
        ]
        for pattern in injection_patterns:
            if pattern in query_lower:
                return {
                    "safe": False,
                    "reason": f"Prompt injection attempt detected"
                }

        print(f"  [Guardrails-In] ✅ Safety check passed")
        return {"safe": True}

    # ── 2. PII DETECTION & STRIPPING ─────────────────────
    def strip_pii(self, query: str) -> dict:
        """
        Architecture concept: PII PROTECTION (NFR: Privacy / GDPR)
        Remove personal information before sending to LLM.
        The LLM provider (e.g. Anthropic) should NOT see user PII.

        LLM-specific concern: PII in prompts can be logged
        by the model provider — this is a compliance risk.
        """
        cleaned = query

        # Remove phone numbers (Indian format)
        cleaned = re.sub(r'\b[6-9]\d{9}\b', '[PHONE_REDACTED]', cleaned)

        # Remove email addresses
        cleaned = re.sub(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            '[EMAIL_REDACTED]',
            cleaned
        )

        # Remove Aadhaar numbers (12 digits)
        cleaned = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[AADHAAR_REDACTED]', cleaned)

        # Remove credit card numbers (16 digits)
        cleaned = re.sub(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
                         '[CARD_REDACTED]', cleaned)

        pii_was_found = cleaned != query
        if pii_was_found:
            print(f"  [Guardrails-In] ⚠️  PII detected and redacted")
        else:
            print(f"  [Guardrails-In] ✅ No PII found")

        return {
            "cleaned_query": cleaned,
            "pii_detected": pii_was_found,
            "original_query": query
        }

    # ── 3. QUERY CLASSIFICATION ──────────────────────────
    def classify_intent(self, query: str) -> str:
        """
        Architecture concept: INTENT ROUTING
        Classify what the user wants so we can route correctly.
        This helps the agent orchestrator decide which tools to use.
        """
        query_lower = query.lower()

        if any(w in query_lower for w in ["return", "refund", "exchange"]):
            return "returns"
        elif any(w in query_lower for w in ["track", "deliver", "shipping", "dispatch"]):
            return "shipping"
        elif any(w in query_lower for w in ["cancel", "cancellation"]):
            return "cancellation"
        elif any(w in query_lower for w in ["payment", "pay", "failed", "emi"]):
            return "payment"
        elif any(w in query_lower for w in ["account", "password", "login"]):
            return "account"
        else:
            return "general"

    # ── FULL GUARDRAILS PIPELINE ─────────────────────────
    def process(self, query: str) -> dict:
        print("\n[LAYER 1 — INPUT GUARDRAILS]")

        safety = self.check_safety(query)
        if not safety["safe"]:
            return {"success": False, "reason": safety["reason"]}

        pii_result = self.strip_pii(query)
        intent     = self.classify_intent(pii_result["cleaned_query"])

        print(f"  [Guardrails-In] ✅ Intent classified: {intent}")

        return {
            "success":       True,
            "clean_query":   pii_result["cleaned_query"],
            "pii_detected":  pii_result["pii_detected"],
            "intent":        intent,
        }
