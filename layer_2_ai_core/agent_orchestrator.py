# layer_2_ai_core/agent_orchestrator.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — AI Core: Agent Orchestrator
#
# Architecture concept taught here:
#   - Agentic AI pattern: LLM decides which tool to use
#   - Tool calling: structured API calls from AI
#   - Multi-step reasoning: plan → act → observe → respond
#
# This is the "new" part of LLM architecture (2024+)
# Classic chatbots couldn't decide to look up a live order.
# Agents can.
# ══════════════════════════════════════════════════════

from config.settings import AVAILABLE_TOOLS, MIN_CONFIDENCE


class AgentOrchestrator:
    """
    ARCHITECTURE ROLE: Decides if the LLM needs to call
    external tools (APIs, databases) to answer the query.

    Agent = LLM + Tools + Memory + Planning

    Example: User asks "Where is my order ORD123?"
    Classic bot: searches static FAQ (doesn't know)
    Agent: calls order_lookup API with ORD123 → gets real data
    """

    def __init__(self):
        # Simulate tool results (in production: real API calls)
        self._mock_orders = {
            "ORD001": {"status": "Out for delivery", "eta": "Today by 8 PM"},
            "ORD002": {"status": "Delivered", "date": "2 days ago"},
            "ORD003": {"status": "Processing", "eta": "3-5 business days"},
        }
        self._mock_refunds = {
            "REF001": {"status": "Initiated", "amount": "₹1,299", "eta": "3 days"},
            "REF002": {"status": "Completed", "amount": "₹499"},
        }

    # ── TOOL: ORDER LOOKUP ───────────────────────────────
    def order_lookup(self, order_id: str) -> dict:
        """
        Architecture concept: TOOL CALLING
        Agent calls this when it detects an order number in query.
        In production: REST call to Order Management System.
        """
        print(f"  [Agent] 🔧 Tool: order_lookup({order_id})")
        order = self._mock_orders.get(order_id.upper())
        if order:
            return {"found": True, "order_id": order_id, **order}
        return {"found": False, "order_id": order_id,
                "message": "Order not found. Check the order ID."}

    # ── TOOL: REFUND STATUS ──────────────────────────────
    def refund_status(self, refund_id: str) -> dict:
        """Check refund status via simulated API."""
        print(f"  [Agent] 🔧 Tool: refund_status({refund_id})")
        refund = self._mock_refunds.get(refund_id.upper())
        if refund:
            return {"found": True, "refund_id": refund_id, **refund}
        return {"found": False, "refund_id": refund_id,
                "message": "Refund ID not found."}

    # ── TOOL: ESCALATE TO HUMAN ──────────────────────────
    def escalate_to_human(self, reason: str, session_id: str) -> dict:
        """
        Architecture concept: HUMAN IN THE LOOP
        When AI can't help, gracefully hand off to a human agent.
        In production: creates a Zendesk ticket, notifies agent queue.
        """
        print(f"  [Agent] 🔧 Tool: escalate_to_human({reason})")
        ticket_id = f"TKT{hash(session_id) % 9999:04d}"
        return {
            "escalated": True,
            "ticket_id": ticket_id,
            "message":   f"Ticket #{ticket_id} created. An agent will contact you within 2 hours.",
            "reason":    reason
        }

    # ── DECIDE WHICH TOOLS TO USE ────────────────────────
    def decide_tools(self, query: str, intent: str) -> list:
        """
        Architecture concept: TOOL SELECTION
        Scan query for signals that a tool is needed.
        In production: the LLM itself decides via function calling.
        Here we use rule-based detection for clarity.
        """
        tools_needed = []
        query_upper  = query.upper()

        # Detect order numbers (ORDxxx pattern)
        import re
        order_matches = re.findall(r'\bORD\w{3,6}\b', query_upper)
        if order_matches:
            tools_needed.append(("order_lookup", order_matches[0]))

        # Detect refund IDs
        refund_matches = re.findall(r'\bREF\w{3,6}\b', query_upper)
        if refund_matches:
            tools_needed.append(("refund_status", refund_matches[0]))

        return tools_needed

    # ── FULL AGENT PIPELINE ──────────────────────────────
    def process(self, query: str, intent: str, session_id: str) -> dict:
        """
        Agent decides: do I need tools? If yes, call them.
        Return tool results to be added to the LLM context.
        """
        print("\n[LAYER 2 — AGENT ORCHESTRATOR]")

        tools_to_call = self.decide_tools(query, intent)
        tool_results  = []

        if not tools_to_call:
            print(f"  [Agent] ℹ️  No tools needed for this query")
        else:
            for tool_name, arg in tools_to_call:
                if tool_name == "order_lookup":
                    result = self.order_lookup(arg)
                elif tool_name == "refund_status":
                    result = self.refund_status(arg)
                tool_results.append({
                    "tool":   tool_name,
                    "arg":    arg,
                    "result": result
                })

        return {
            "tools_called": len(tool_results),
            "tool_results": tool_results,
            "needs_human":  False   # set True if confidence low
        }
