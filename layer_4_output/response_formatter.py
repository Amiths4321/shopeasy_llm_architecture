# layer_4_output/response_formatter.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Output Layer: Response Formatter
#
# Architecture concept taught here:
#   - Response design: how to present AI answers
#   - Observability: logging metrics for monitoring
#   - NFR: Consistency in response format
# ══════════════════════════════════════════════════════

from datetime import datetime
from colorama import Fore, Style, init
init(autoreset=True)


class ResponseFormatter:
    """
    ARCHITECTURE ROLE: Formats the final response for the user
    and logs metrics for observability.

    Observability (NFR) means tracking:
    - Latency: was the response fast enough?
    - Token cost: are we within budget?
    - Confidence: are answers accurate?
    - Escalation rate: how often does AI fail?
    """

    def __init__(self):
        self._response_log = []   # In prod: send to Datadog / CloudWatch

    def format_response(
        self,
        response:     str,
        confidence:   float,
        escalate:     bool,
        tool_results: list,
        latency_ms:   int,
        session_id:   str,
        intent:       str
    ) -> dict:
        """
        Build the final structured response object.
        In production this becomes the JSON API response.
        """
        print("\n[LAYER 4 — RESPONSE FORMATTER]")

        # Append confidence note if low
        formatted = response
        if escalate:
            formatted += (
                "\n\n⚠️ *Our AI wasn't fully confident. "
                "A support agent will follow up shortly.*"
            )

        # Add tool result summaries if agent called APIs
        tool_summary = ""
        for t in tool_results:
            r = t["result"]
            if t["tool"] == "order_lookup" and r.get("found"):
                tool_summary = (f"\n📦 Live order data: "
                                f"Status = {r.get('status', 'N/A')}, "
                                f"ETA = {r.get('eta', 'N/A')}")
            elif t["tool"] == "refund_status" and r.get("found"):
                tool_summary = (f"\n💰 Live refund data: "
                                f"Status = {r.get('status', 'N/A')}, "
                                f"Amount = {r.get('amount', 'N/A')}")

        if tool_summary:
            formatted = tool_summary + "\n\n" + formatted

        # Log for observability
        log_entry = {
            "timestamp":  datetime.now().isoformat(),
            "session_id": session_id,
            "intent":     intent,
            "latency_ms": latency_ms,
            "confidence": confidence,
            "escalated":  escalate,
            "tools_used": len(tool_results) > 0,
        }
        self._response_log.append(log_entry)

        print(f"  [Formatter] ✅ Response ready | "
              f"latency={latency_ms}ms | "
              f"confidence={confidence} | "
              f"escalate={escalate}")

        return {
            "answer":       formatted,
            "confidence":   confidence,
            "escalated":    escalate,
            "latency_ms":   latency_ms,
            "session_id":   session_id,
        }

    def print_to_terminal(self, result: dict):
        """Pretty print the final answer for terminal demo."""
        print("\n" + "="*60)
        print(Fore.CYAN + "🤖 SHOPEASY AI ASSISTANT")
        print("="*60)
        print(Fore.WHITE + result["answer"])
        print("-"*60)
        conf_color = Fore.GREEN if result["confidence"] >= 0.6 else Fore.YELLOW
        print(conf_color +
              f"  Confidence: {result['confidence']} | "
              f"Latency: {result['latency_ms']}ms | "
              f"Escalated: {result['escalated']}")
        print(Style.RESET_ALL + "="*60 + "\n")

    def get_metrics_summary(self) -> dict:
        """
        Architecture concept: OBSERVABILITY DASHBOARD
        Summary of all requests — what a solution architect
        would monitor in Datadog or CloudWatch.
        """
        if not self._response_log:
            return {}

        avg_latency    = sum(r["latency_ms"] for r in self._response_log) / len(self._response_log)
        avg_confidence = sum(r["confidence"] for r in self._response_log) / len(self._response_log)
        escalation_rate = sum(1 for r in self._response_log if r["escalated"]) / len(self._response_log)

        return {
            "total_requests":   len(self._response_log),
            "avg_latency_ms":   round(avg_latency, 0),
            "avg_confidence":   round(avg_confidence, 2),
            "escalation_rate":  f"{escalation_rate*100:.0f}%",
        }
