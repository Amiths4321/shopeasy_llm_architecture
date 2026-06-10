# ShopEasy — LLM Solution Architecture in Python
## Learn Solution Architecture by running real code

This project mirrors the **3-view LLM Solution Architecture** we studied.
Every folder = one layer of the architecture.

```
shopeasy_llm_architecture/
│
├── config/                   ← PHYSICAL VIEW: configuration & settings
│   └── settings.py           ← API keys, model names, thresholds
│
├── layer_1_input/            ← LOGICAL: Input Layer
│   ├── api_gateway.py        ← Auth + rate limiting
│   └── guardrails_input.py   ← PII stripping + safety filter
│
├── layer_2_ai_core/          ← LOGICAL: AI Core (the LLM brain)
│   ├── prompt_engine.py      ← Prompt templates + context builder
│   ├── llm_engine.py         ← LLM call (Anthropic Claude)
│   ├── rag_retriever.py      ← RAG: embed + search + inject
│   └── agent_orchestrator.py ← Agent: plan + tools + memory
│
├── layer_3_data/             ← LOGICAL: Data & Memory Layer
│   ├── vector_store.py       ← Vector DB simulation (in-memory)
│   └── memory_store.py       ← Conversation history / session cache
│
├── layer_4_output/           ← LOGICAL: Output Layer
│   ├── guardrails_output.py  ← Fact check + tone filter
│   └── response_formatter.py ← Format + stream response
│
├── tests/                    ← Test each layer independently
│   └── test_all_layers.py
│
└── main.py                   ← Run the full pipeline end-to-end
```

## How to run

1. Install dependencies:
   ```
   pip install anthropic python-dotenv colorama
   ```

2. Add your Anthropic API key to `.env`:
   ```
   ANTHROPIC_API_KEY=your_key_here
   ```

3. Run the full pipeline:
   ```
   python main.py
   ```

4. Test each layer independently:
   ```
   python tests/test_all_layers.py
   ```

## Architecture concept each file teaches you

| File | Architecture concept |
|------|---------------------|
| `config/settings.py` | Physical view — named products & config |
| `layer_1_input/api_gateway.py` | NFR: Security, rate limiting |
| `layer_1_input/guardrails_input.py` | NFR: Safety, PII protection |
| `layer_2_ai_core/prompt_engine.py` | Logical: Prompt template design |
| `layer_2_ai_core/llm_engine.py` | Physical: LLM API integration |
| `layer_2_ai_core/rag_retriever.py` | Pattern: RAG architecture |
| `layer_2_ai_core/agent_orchestrator.py` | Pattern: Agentic AI |
| `layer_3_data/vector_store.py` | Data layer: Vector DB |
| `layer_3_data/memory_store.py` | NFR: Stateful sessions |
| `layer_4_output/guardrails_output.py` | NFR: Output safety |
| `layer_4_output/response_formatter.py` | Logical: Response design |
