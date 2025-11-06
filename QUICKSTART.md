# 🚀 Quick Start Guide

Welcome to the AI CLI Assistant! Follow these steps to get started.

## Prerequisites

1. **Python 3.8+** - [Download here](https://www.python.org/downloads/)
2. **Ollama** - [Download here](https://ollama.ai)
3. **Git** (optional, for git features)

## Installation

### Option 1: Automated Setup (Recommended)

**Windows:**

```bash
setup.bat
```

**Linux/Mac:**

```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

1. **Install Ollama and pull llama3 model:**

   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```

2. **Create virtual environment:**

   ```bash
   python -m venv venv

   # On Windows:
   venv\Scripts\activate

   # On Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Assistant

1. **Start Ollama** (if not already running):

   ```bash
   ollama serve
   ```

2. **Run the assistant:**
   ```bash
   python main.py
   ```

## First Steps

Once the assistant is running, try these commands:

```bash
# Get help
help

# Explain a file
ai explain main.py

# Edit a file
ai edit config.py --task "add comments"

# Run a command
ai run "ls -la"

# Git status
ai git status

# General chat
ai chat what does this project do?
```

## Common Commands

| Command                          | Description             |
| -------------------------------- | ----------------------- |
| `help`                           | Show help message       |
| `ai explain <file>`              | Explain code in a file  |
| `ai edit <file> --task "<task>"` | Edit a file with AI     |
| `ai run "<command>"`             | Execute a shell command |
| `ai commit "<message>"`          | Git commit with AI      |
| `ai test`                        | Run tests with analysis |
| `ai chat <message>`              | Chat with the AI        |
| `exit` or `quit`                 | Exit the assistant      |

## Configuration

Edit [`config.py`](config.py) to customize:

- **Model settings**: Change `DEFAULT_MODEL` to use different LLM
- **Temperature**: Adjust `TEMPERATURE` for creativity (0.0-1.0)
- **Memory**: Change `MAX_MEMORY_LENGTH` for conversation history
- **Safety**: Modify `SAFE_COMMANDS` and `BLOCKED_COMMANDS`

## Troubleshooting

### Ollama not found

- Make sure Ollama is installed and in your PATH
- Try running `ollama --version`

### Model not loaded

- Pull the required models:
  ```bash
  ollama pull llama3
  ollama pull nomic-embed-text
  ```

### Import errors

- Make sure all dependencies are installed:
  ```bash
  pip install -r requirements.txt
  ```

### Slow responses

- First run downloads embeddings (may be slow)
- Subsequent runs will be faster
- Try reducing `MAX_TOKENS` in `config.py`

## Features Overview

### 🧠 AI Agents

- **Core Agent**: Main orchestrator
- **Command Agent**: Safe command execution
- **Edit Agent**: Code editing and refactoring

### 🛠️ Tools

- Code analysis and explanation
- File operations
- Terminal command execution
- Git operations
- Python code execution

### 💾 Memory & Context

- Conversation history persistence
- Vector-based semantic search
- MCP (Model Context Protocol) support
- Project context awareness

## Advanced Usage

### Index your project for better context:

```python
from context.context_manager import ContextManager

cm = ContextManager()
cm.index_project(".")
```

### Use different models:

Edit `config.py`:

```python
DEFAULT_MODEL = "codellama"  # or mistral, mixtral, etc.
```

### Enable MCP server:

Edit `config.py`:

```python
MCP_ENABLED = True
MCP_SERVER_URL = "http://localhost:8080"
```

## Next Steps

1. Index your project for semantic search
2. Try editing some code with AI assistance
3. Explore different commands and features
4. Customize settings in `config.py`

## Need Help?

- Type `help` in the assistant
- Check the [README.md](README.md)
- Review code in individual modules

Happy coding! 🎉
