# layer_2_ai_core/llm_engine.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — AI Core: LLM Engine
# PHYSICAL VIEW — Named product: Qwen2.5VL on Ollama (remote GPU)
#
# Architecture concept taught here:
#   - LLM API integration (the actual AI call)
#   - NFR: Latency measurement
#   - NFR: Error handling & fallback
#   - Physical decision: which model, which provider
# ══════════════════════════════════════════════════════

import time
import requests
from config.settings import (
    LLM_BASE_URL, LLM_MODEL,
    LLM_MAX_TOKENS, LLM_TEMPERATURE
)


class LLMEngine:
    """
    ARCHITECTURE ROLE: The intelligence layer.
    Wraps the Ollama /api/chat call with error handling,
    latency tracking, and fallback behaviour.

    Physical decision recorded here:
    - Provider: Ollama (self-hosted)
    - Model: qwen2.5vl:latest
    - Hosting: Remote GPU server at 10.22.39.192

    To swap to another provider: change __init__ and generate()
    Everything else in the architecture stays the same.
    This is called the "swappable AI core" pattern.
    """

    def __init__(self):
        self.chat_url = f"{LLM_BASE_URL}/api/chat"
        self.model    = LLM_MODEL

    def generate(
        self,
        system_prompt: str,
        messages:      list,
    ) -> dict:
        """
        Make the LLM API call and track performance metrics.

        Returns dict with:
        - response:      the text answer
        - input_tokens:  tokens consumed (for cost tracking)
        - output_tokens: tokens generated
        - latency_ms:    response time (NFR: performance)
        - success:       whether the call succeeded
        """
        print("\n[LAYER 2 — LLM ENGINE]")
        print(f"  [LLM] Calling {self.model} via Ollama...")

        # Prepend system message in Ollama format
        ollama_messages = [{"role": "system", "content": system_prompt}] + messages

        payload = {
            "model":   self.model,
            "messages": ollama_messages,
            "stream":  False,
            "options": {
                "temperature": LLM_TEMPERATURE,
                "num_predict": LLM_MAX_TOKENS,
            },
        }

        start_time = time.time()

        try:
            resp = requests.post(self.chat_url, json=payload, timeout=120)
            resp.raise_for_status()
            data = resp.json()

            latency_ms    = int((time.time() - start_time) * 1000)
            answer        = data["message"]["content"]
            input_tokens  = data.get("prompt_eval_count", 0)
            output_tokens = data.get("eval_count", 0)

            print(f"  [LLM] Response in {latency_ms}ms "
                  f"| {input_tokens} in / {output_tokens} out tokens")

            return {
                "success":       True,
                "response":      answer,
                "input_tokens":  input_tokens,
                "output_tokens": output_tokens,
                "latency_ms":    latency_ms,
                "model":         self.model,
            }

        except requests.exceptions.ConnectionError:
            return self._fallback(f"Cannot reach Ollama server at {LLM_BASE_URL}")

        except requests.exceptions.Timeout:
            return self._fallback("Ollama request timed out (>120s).")

        except requests.exceptions.HTTPError as e:
            return self._fallback(f"Ollama HTTP error: {e}")

        except Exception as e:
            return self._fallback(f"Unexpected error: {str(e)}")

    def _fallback(self, error: str) -> dict:
        """
        Architecture concept: GRACEFUL DEGRADATION (NFR: Reliability)
        When the LLM fails, don't crash — return a safe fallback.
        """
        print(f"  [LLM] {error}")
        return {
            "success":    False,
            "response":   ("I'm having trouble right now. "
                           "Please call us at 1800-123-4567 or "
                           "email support@shopeasy.in"),
            "error":      error,
            "latency_ms": 0,
        }
