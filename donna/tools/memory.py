"""
Memory tools — persistent user memory for DONNA.
Stores facts, preferences, and context about the user in a local JSON file.
"""

import json
import os
from datetime import datetime

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "memory.json")


def _load_memories() -> list[dict]:
    path = os.path.abspath(MEMORY_FILE)
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)


def _save_memories(memories: list[dict]) -> None:
    path = os.path.abspath(MEMORY_FILE)
    with open(path, "w") as f:
        json.dump(memories, f, indent=2)


def get_all_memories_text() -> str:
    """Return all memories as a formatted string for system prompt injection."""
    memories = _load_memories()
    if not memories:
        return ""
    lines = []
    for m in memories:
        lines.append(f"- [{m['category']}] {m['content']}")
    return "\n".join(lines)


def register(mcp):

    @mcp.tool()
    def remember(content: str, category: str = "general") -> str:
        """Save a fact or preference about the user to long-term memory.

        Use this whenever the user shares personal info, preferences, or
        anything worth remembering across sessions.

        Args:
            content: The fact to remember (e.g. "User's name is Khush")
            category: Category like 'personal', 'preference', 'work', 'general'
        """
        memories = _load_memories()
        memory = {
            "content": content,
            "category": category,
            "timestamp": datetime.now().isoformat(),
        }
        memories.append(memory)
        _save_memories(memories)
        return f"Got it, boss. I'll remember that."

    @mcp.tool()
    def recall_memories(query: str = "") -> str:
        """Recall stored memories about the user.

        Args:
            query: Optional keyword to filter memories. Leave empty to get all.
        """
        memories = _load_memories()
        if not memories:
            return "I don't have any memories stored yet, boss."

        if query:
            query_lower = query.lower()
            memories = [
                m for m in memories
                if query_lower in m["content"].lower()
                or query_lower in m["category"].lower()
            ]

        if not memories:
            return f"Nothing matching '{query}' in my memory, boss."

        lines = []
        for m in memories:
            lines.append(f"[{m['category']}] {m['content']}")
        return "\n".join(lines)

    @mcp.tool()
    def forget(content: str) -> str:
        """Remove a specific memory that matches the given text.

        Args:
            content: Text to match against stored memories for removal.
        """
        memories = _load_memories()
        query_lower = content.lower()
        updated = [m for m in memories if query_lower not in m["content"].lower()]

        if len(updated) == len(memories):
            return "Couldn't find that in my memory, boss."

        removed = len(memories) - len(updated)
        _save_memories(updated)
        return f"Done. Removed {removed} memory entry."
