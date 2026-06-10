# main.py
# ══════════════════════════════════════════════════════
# FULL PIPELINE — Runs all 4 layers end to end
#
# This is the "Solution Architecture in code":
#
#  User query
#      ↓
#  [Layer 1] API Gateway   → auth + rate limit
#      ↓
#  [Layer 1] Input Guardrails → PII strip + safety
#      ↓
#  [Layer 2] RAG Retriever    → search private knowledge
#  [Layer 2] Agent            → call live APIs if needed
#  [Layer 2] Prompt Engine    → build LLM prompt
#  [Layer 2] LLM Engine       → call Claude
#      ↓
#  [Layer 3] Memory Store     → save conversation
#      ↓
#  [Layer 4] Output Guardrails → safety + confidence
#  [Layer 4] Response Formatter → format + log
#      ↓
#  Final answer to user
# ══════════════════════════════════════════════════════

from colorama import Fore, Style, init
init(autoreset=True)

# ── Import all layers ─────────────────────────────────
from layer_1_input.api_gateway       import APIGateway
from layer_1_input.guardrails_input  import InputGuardrails
from layer_2_ai_core.rag_retriever   import RAGRetriever
from layer_2_ai_core.agent_orchestrator import AgentOrchestrator
from layer_2_ai_core.prompt_engine   import PromptEngine
from layer_2_ai_core.llm_engine      import LLMEngine
from layer_3_data.vector_store       import VectorStore
from layer_3_data.memory_store       import MemoryStore
from layer_4_output.guardrails_output import OutputGuardrails
from layer_4_output.response_formatter import ResponseFormatter


class ShopEasyAIPipeline:
    """
    The complete LLM Solution Architecture as runnable code.
    Each method call = one layer of the architecture.
    """

    def __init__(self):
        print(Fore.CYAN + "\n🏗️  Initialising ShopEasy LLM Architecture...")

        # PHYSICAL VIEW: initialise named components
        vector_store = VectorStore()

        # All layers wired together (dependency injection)
        self.gateway    = APIGateway()
        self.input_grd  = InputGuardrails()
        self.rag        = RAGRetriever(vector_store)
        self.agent      = AgentOrchestrator()
        self.prompt_eng = PromptEngine()
        self.llm        = LLMEngine()
        self.memory     = MemoryStore()
        self.output_grd = OutputGuardrails()
        self.formatter  = ResponseFormatter()

        print(Fore.GREEN + "✅ All layers ready\n" + Style.RESET_ALL)

    def process_query(
        self,
        user_id:    str,
        token:      str,
        query:      str,
        session_id: str
    ) -> dict:
        """
        Run the full architecture pipeline for one user query.
        """
        print(Fore.YELLOW +
              f"\n{'─'*60}\n"
              f"  USER: {query}\n"
              f"{'─'*60}" + Style.RESET_ALL)

        # ══ LAYER 1: INPUT ══════════════════════════════
        gateway_result = self.gateway.process(user_id, token, query)
        if not gateway_result["success"]:
            return {"error": gateway_result["reason"], "layer": "gateway"}

        guardrail_result = self.input_grd.process(gateway_result["query"])
        if not guardrail_result["success"]:
            return {"error": guardrail_result["reason"], "layer": "input_guardrails"}

        clean_query = guardrail_result["clean_query"]
        intent      = guardrail_result["intent"]

        # ══ LAYER 3: DATA (fetch before AI core) ════════
        history = self.memory.get_formatted_history(session_id)

        # ══ LAYER 2: AI CORE ════════════════════════════
        # 2a. RAG — retrieve relevant knowledge
        rag_result = self.rag.retrieve_and_format(clean_query)

        # 2b. Agent — call live APIs if needed
        agent_result = self.agent.process(clean_query, intent, session_id)

        # 2c. Inject tool results into RAG context
        full_context = rag_result["context"]
        if agent_result["tool_results"]:
            tool_context = "\n\n[LIVE DATA FROM SYSTEMS]\n"
            for t in agent_result["tool_results"]:
                tool_context += f"{t['tool']}: {t['result']}\n"
            full_context = tool_context + "\n" + full_context

        # 2d. Build prompt
        system_prompt, messages = self.prompt_eng.build_prompt_messages(
            query       = clean_query,
            rag_context = full_context,
            history     = history,
            intent      = intent
        )

        # 2e. Call the LLM
        llm_result = self.llm.generate(system_prompt, messages)

        # ══ LAYER 3: MEMORY — save this turn ════════════
        self.memory.add_turn(session_id, clean_query, llm_result["response"])

        # ══ LAYER 4: OUTPUT ══════════════════════════════
        output_check = self.output_grd.process(
            response    = llm_result["response"],
            rag_covered = rag_result["covered"]
        )

        final = self.formatter.format_response(
            response     = output_check["response"],
            confidence   = output_check["confidence"],
            escalate     = output_check["escalate"],
            tool_results = agent_result["tool_results"],
            latency_ms   = llm_result.get("latency_ms", 0),
            session_id   = session_id,
            intent       = intent
        )

        self.formatter.print_to_terminal(final)
        return final


# ── DEMO: Run sample queries ──────────────────────────
if __name__ == "__main__":
    pipeline = ShopEasyAIPipeline()
    session  = "user_session_001"
    user_id  = "user_42"
    token    = "Bearer demo_token_xyz"

    # Test queries — each exercises different parts of architecture
    test_queries = [
        "How do I return an item I bought last week?",
        "Where is my order ORD001?",                  # triggers agent tool call
        "What payment methods does ShopEasy support?",
        "How do I cancel my order?",
    ]

    for query in test_queries:
        pipeline.process_query(user_id, token, query, session)
        input(Fore.CYAN + "\n  [Press Enter for next query...]" + Style.RESET_ALL)

    # Print observability summary
    print(Fore.CYAN + "\n📊 OBSERVABILITY METRICS SUMMARY")
    print("="*40 + Style.RESET_ALL)
    metrics = pipeline.formatter.get_metrics_summary()
    for k, v in metrics.items():
        print(f"  {k}: {v}")
