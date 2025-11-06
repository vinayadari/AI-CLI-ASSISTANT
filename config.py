"""Configuration settings for the AI CLI Assistant."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
CACHE_DIR = DATA_DIR / "cache"
LOGS_DIR = DATA_DIR / "logs"

for directory in [DATA_DIR, EMBEDDINGS_DIR, CACHE_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

DEFAULT_MODEL = "llama3"
OLLAMA_BASE_URL = "http://localhost:11434"
TEMPERATURE = 0.7
MAX_TOKENS = 2048

MEMORY_TYPE = "buffer"  # Options: buffer, summary, vector
MAX_MEMORY_LENGTH = 10
CONVERSATION_HISTORY_FILE = BASE_DIR / "memory" / "conversation_history.json"

VECTORSTORE_TYPE = "faiss"  # Options: faiss, chroma
EMBEDDING_MODEL = "nomic-embed-text"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

MCP_ENABLED = True
MCP_SERVER_URL = "http://localhost:8080"

SAFE_COMMANDS = [
    "ls", "dir", "pwd", "cat", "echo", "grep", "find",
    "git status", "git log", "git diff", "git branch",
    "pytest", "python", "pip list", "npm test"
]

BLOCKED_COMMANDS = [
    "rm -rf", "del /f", "format", "shutdown", "reboot",
    "dd if=", "mkfs", "> /dev/"
]

CLI_PROMPT = "vertex> "
CLI_WELCOME_MESSAGE = """
╔══════════════════════════════════════════════════════════╗
║          🤖 Vertex AI Assistant - Qoder Edition         ║
║                  Powered by LLaMA 3                      ║
╚══════════════════════════════════════════════════════════╝

Type 'help' for commands, 'exit' to quit.
"""

USE_NLP_PARSING = True
NLP_MODEL = "en_core_web_sm"

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = LOGS_DIR / "ai_cli.log"
