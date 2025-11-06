"""Memory store for conversation history and context."""
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from config import CONVERSATION_HISTORY_FILE, MAX_MEMORY_LENGTH
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MemoryStore:
    """Manages conversation memory and history."""

    def __init__(self):
        """Initialize memory store."""
        self.messages = []
        self.history_file = CONVERSATION_HISTORY_FILE
        self._load_history()

    def _load_history(self):
        """Load conversation history from file."""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)

                self.messages = history[-MAX_MEMORY_LENGTH:]

                logger.info(f"Loaded {len(history)} history items")
        except Exception as e:
            logger.warning(f"Could not load history: {e}")

    def _save_history(self):
        """Save conversation history to file."""
        try:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)

            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, indent=2)

            logger.debug("Saved conversation history")
        except Exception as e:
            logger.error(f"Error saving history: {e}")

    def add_interaction(self, user_input: str, ai_response: str):
        """Add an interaction to memory."""
        self.messages.append({
            'timestamp': datetime.now().isoformat(),
            'input': user_input,
            'output': ai_response
        })
        if len(self.messages) > MAX_MEMORY_LENGTH:
            self.messages = self.messages[-MAX_MEMORY_LENGTH:]
        self._save_history()

    def get_history(self, n: int = 10) -> List[Dict[str, str]]:
        """Get recent conversation history."""
        return self.messages[-n:]

    def clear(self):
        """Clear all memory."""
        self.messages = []
        logger.info("Memory cleared")

    def export_history(self, output_file: str):
        """Export conversation history to a file."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, indent=2)
            logger.info(f"Exported history to {output_file}")
        except Exception as e:
            logger.error(f"Error exporting history: {e}")
