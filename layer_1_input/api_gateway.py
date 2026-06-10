# layer_1_input/api_gateway.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Input Layer: API Gateway
#
# Architecture concept taught here:
#   - NFR: Security (authentication)
#   - NFR: Rate limiting (throttling)
#   - NFR: Input validation
#
# In production this would be: AWS API Gateway + Cognito
# Here we simulate it in pure Python so you can see the logic
# ══════════════════════════════════════════════════════

import time
from config.settings import MAX_REQUESTS_PER_MINUTE, MAX_QUERY_LENGTH


class APIGateway:
    """
    ARCHITECTURE ROLE: First line of defence.
    Every request passes through here before touching the AI core.

    Real-world equivalent: AWS API Gateway + AWS Cognito
    """

    def __init__(self):
        # Simulates a rate-limit counter per user session
        self._request_log: dict = {}   # { user_id: [timestamps] }

    # ── 1. AUTHENTICATION ────────────────────────────────
    def authenticate(self, user_id: str, token: str) -> dict:
        """
        Architecture concept: AUTHENTICATION
        Verify the user is who they say they are.
        In production: validate JWT token via Cognito / Auth0
        """
        # Simulated token check (in prod: verify JWT signature)
        if not user_id or not token:
            return {"success": False, "reason": "Missing credentials"}

        if not token.startswith("Bearer "):
            return {"success": False, "reason": "Invalid token format"}

        print(f"  [Gateway] ✅ Auth passed for user: {user_id}")
        return {"success": True, "user_id": user_id}

    # ── 2. RATE LIMITING ─────────────────────────────────
    def check_rate_limit(self, user_id: str) -> dict:
        """
        Architecture concept: RATE LIMITING (NFR: Availability)
        Prevent one user from overloading the system.
        In production: AWS API Gateway throttling rules
        """
        now = time.time()
        window = 60  # 1 minute window

        # Clean up old timestamps outside window
        if user_id not in self._request_log:
            self._request_log[user_id] = []

        self._request_log[user_id] = [
            t for t in self._request_log[user_id]
            if now - t < window
        ]

        count = len(self._request_log[user_id])
        if count >= MAX_REQUESTS_PER_MINUTE:
            return {
                "success": False,
                "reason": f"Rate limit hit: {count}/{MAX_REQUESTS_PER_MINUTE} req/min"
            }

        self._request_log[user_id].append(now)
        print(f"  [Gateway] ✅ Rate limit OK ({count+1}/{MAX_REQUESTS_PER_MINUTE})")
        return {"success": True}

    # ── 3. INPUT VALIDATION ──────────────────────────────
    def validate_input(self, query: str) -> dict:
        """
        Architecture concept: INPUT VALIDATION (NFR: Reliability)
        Reject malformed or oversized inputs before they waste LLM tokens.
        """
        if not query or not query.strip():
            return {"success": False, "reason": "Empty query"}

        if len(query) > MAX_QUERY_LENGTH:
            return {
                "success": False,
                "reason": f"Query too long ({len(query)} chars, max {MAX_QUERY_LENGTH})"
            }

        print(f"  [Gateway] ✅ Input valid ({len(query)} chars)")
        return {"success": True, "cleaned_query": query.strip()}

    # ── FULL GATEWAY PIPELINE ────────────────────────────
    def process(self, user_id: str, token: str, query: str) -> dict:
        """
        Run all gateway checks in sequence.
        If any fails, stop and return error. Never reach the LLM.
        """
        print("\n[LAYER 1 — API GATEWAY]")

        auth = self.authenticate(user_id, token)
        if not auth["success"]:
            return {"success": False, "stage": "auth", "reason": auth["reason"]}

        rate = self.check_rate_limit(user_id)
        if not rate["success"]:
            return {"success": False, "stage": "rate_limit", "reason": rate["reason"]}

        validated = self.validate_input(query)
        if not validated["success"]:
            return {"success": False, "stage": "validation", "reason": validated["reason"]}

        return {"success": True, "query": validated["cleaned_query"]}
