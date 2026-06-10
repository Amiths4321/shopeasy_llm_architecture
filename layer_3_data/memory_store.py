# layer_3_data/memory_store.py
# ══════════════════════════════════════════════════════
# LOGICAL VIEW — Data Layer: Conversation Memory
#
# Architecture concept taught here:
#   - NFR: Stateful sessions (user context persists)
#   - LLM-specific: Context window management
#   - Physical: Redis in production
#
# Why this matters: LLMs are stateless by default.
# If a user says "what about my second order?" the LLM
# has no idea what the first order was unless YOU store
# and send back the conversation history.
# ══════════════════════════════════════════════════════

from datetime import datetime


class MemoryStore:
    """
    ARCHITECTURE ROLE: Gives the LLM short-term memory.
    Stores conversation turns per session.

    Real-world equivalent: Redis + session management
    Context window concern: LLMs have token limits.
    We only keep last N turns to avoid exceeding them.
    """

    MAX_TURNS = 6  # Keep last 6 exchanges (NFR: cost control)

    def __init__(self):
        self._sessions: dict = {}  # { session_id: [messages] }

    def get_history(self, session_id: str) -> list:
        """
        Get conversation history for a session.
        Returns list of {"role": "user"/"assistant", "content": "..."}
        This is injected into the LLM prompt as context.
        """
        return self._sessions.get(session_id, [])

    def add_turn(self, session_id: str, user_msg: str, assistant_msg: str):
        """
        Store a full conversation turn (user + assistant).
        Automatically trims to MAX_TURNS to control token cost.
        """
        if session_id not in self._sessions:
            self._sessions[session_id] = []

        self._sessions[session_id].append({
            "role":      "user",
            "content":   user_msg,
            "timestamp": datetime.now().isoformat()
        })
        self._sessions[session_id].append({
            "role":      "assistant",
            "content":   assistant_msg,
            "timestamp": datetime.now().isoformat()
        })

        # Trim to MAX_TURNS pairs (each pair = 2 messages)
        max_messages = self.MAX_TURNS * 2
        if len(self._sessions[session_id]) > max_messages:
            self._sessions[session_id] = self._sessions[session_id][-max_messages:]

        turns = len(self._sessions[session_id]) // 2
        print(f"  [Memory] 💾 Session {session_id}: {turns} turns stored")

    def get_formatted_history(self, session_id: str) -> list:
        """
        Returns history in the format Anthropic's API expects:
        [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]
        Timestamps are stripped — LLM doesn't need them.
        """
        raw = self.get_history(session_id)
        return [{"role": m["role"], "content": m["content"]} for m in raw]

    def clear_session(self, session_id: str):
        """Clear session — e.g. user logs out."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            print(f"  [Memory] 🗑️  Session {session_id} cleared")

    def get_turn_count(self, session_id: str) -> int:
        history = self.get_history(session_id)
        return len(history) // 2
