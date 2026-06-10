# config/settings.py
# ══════════════════════════════════════════════════════
# PHYSICAL VIEW — Configuration & Named Products
# This is where a Solution Architect names the real
# technologies: which LLM, which model, which thresholds
# ══════════════════════════════════════════════════════

import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM PROVIDER (Physical decision: Qwen on remote GPU server via Ollama) ──
LLM_BASE_URL      = os.getenv("LLM_BASE_URL", "http://10.22.39.192:11434")
LLM_MODEL         = os.getenv("LLM_MODEL", "qwen2.5vl:latest")
LLM_MAX_TOKENS    = 1024
LLM_TEMPERATURE   = 0.3                          # Lower = more factual (NFR: accuracy)

# ── VECTOR DB (Physical decision: in-memory for learning) ──
# In production this would be: Pinecone / Weaviate / Chroma
VECTOR_DB_TYPE    = "in_memory"                  # swap to "pinecone" in prod

# ── GUARDRAILS (NFR: Safety thresholds) ──────────────────
BLOCKED_KEYWORDS  = ["hack", "bomb", "password", "credit card", "ssn"]
PII_PATTERNS      = ["phone", "aadhaar", "pan number"]
MIN_CONFIDENCE    = 0.4                          # below this → escalate to human

# ── API GATEWAY (NFR: Rate limiting) ─────────────────────
MAX_REQUESTS_PER_MINUTE = 10
MAX_QUERY_LENGTH        = 500                    # chars

# ── SHOPEASY KNOWLEDGE BASE ──────────────────────────────
# This is the private data that RAG retrieves from
KNOWLEDGE_BASE = [
    {
        "id": "kb_001",
        "topic": "returns",
        "content": "ShopEasy return policy: Items can be returned within 30 days of delivery. "
                   "Go to My Orders, select the item, click Return. Refund in 5-7 business days."
    },
    {
        "id": "kb_002",
        "topic": "shipping",
        "content": "ShopEasy shipping: Standard delivery 3-5 days (free above ₹499). "
                   "Express delivery 1-2 days at ₹99. Track order in My Orders section."
    },
    {
        "id": "kb_003",
        "topic": "payment",
        "content": "ShopEasy accepts: UPI, credit/debit cards, net banking, EMI, and COD. "
                   "Failed payments are auto-refunded in 3-5 business days."
    },
    {
        "id": "kb_004",
        "topic": "cancellation",
        "content": "Cancel before dispatch: Go to My Orders > Cancel Order. "
                   "After dispatch: Refuse delivery or raise return request after delivery."
    },
    {
        "id": "kb_005",
        "topic": "account",
        "content": "Reset password: Login page > Forgot Password > enter email > check inbox. "
                   "For account issues contact support@shopeasy.in or call 1800-123-4567."
    },
]

# ── AGENT TOOLS (what the agent is allowed to call) ──────
AVAILABLE_TOOLS = ["order_lookup", "refund_status", "escalate_to_human"]
