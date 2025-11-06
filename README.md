# Vertex AI Assistant

An intelligent command-line interface assistant powered by LLaMA 3 and LangChain with advanced NLP capabilities.

## Features

- 🤖 AI-powered code explanation and analysis
- ✏️ Intelligent code editing and refactoring
- 💻 Safe command execution with AI analysis
- 🔍 Semantic code search using vector embeddings (FAISS)
- 📝 Git operations with AI assistance
- 💾 Conversation memory and context management
- 🔌 MCP (Model Context Protocol) integration
- 🧠 **Natural Language Processing** with spaCy for better intent understanding
- 🔧 **Fuzzy File Matching** - handles typos and partial filenames
- 🐍 **AST-based Code Analysis** - real Python bug detection
- 📂 **Multi-Directory Support** - work on any project without restarting
- ✅ **Response Validation** - prevents AI hallucinations
- 🖥️ **Direct Terminal Commands** - execute system commands natively
- 📄 **PDF Operations** - read, search, and extract metadata from PDFs

## Installation

1. **Install Ollama** (for running LLaMA 3 locally)

   - Download from [ollama.ai](https://ollama.ai)
   - Pull the LLaMA 3 model: `ollama pull llama3`

2. **Install Python dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Download spaCy language model** (for NLP features)

   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Run the assistant**
   ```bash
   python main.py
   ```

## Usage

### Natural Language Commands

The assistant understands natural language - just type what you want!

```bash
# File Operations
create a file named test.py and write about REST API best practices
read core_agent.py
show me the config file
list files

# Code Analysis
scan for bugs in the entire project
analyze main.py
find bugs in utils/
explain how authentication works

# Directory Navigation
cd /path/to/your/project
pwd
where am i

# Terminal Commands (executed directly)
cls
mkdir new_folder
dir
ls -la
whoami
git status

# PDF Operations
read document.pdf
search document.pdf for "keyword"
extract metadata from report.pdf

# AI Content Generation
create a file named api.py and write about FastAPI authentication in 30 lines
write to config.json with database connection settings
```

### Traditional AI Commands

```bash
# Get help
help

# Explain code in a file
ai explain main.py

# Edit a file with AI assistance
ai edit utils.py --task "add type hints"

# Run a command with AI analysis
ai run "pytest tests/"

# Git commit with AI
ai commit "add new feature"

# Run tests
ai test

# General conversation
ai chat how does authentication work in this project?
```

## Project Structure

```
qoder-cli/
├── main.py                 # Entry point
├── cli.py                  # CLI interface
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── agents/                 # AI agents
│   ├── core_agent.py      # Main orchestration agent
│   ├── command_agent.py   # Command execution agent
│   └── edit_agent.py      # Code editing agent
├── tools/                  # LangChain tools
│   ├── code_tools.py      # Code analysis tools
│   ├── code_analyzer.py   # AST-based bug detection
│   ├── file_tools.py      # File operations with fuzzy matching
│   ├── terminal_tools.py  # Command execution
│   ├── git_tools.py       # Git operations
│   └── pdf_tools.py       # PDF reading and search
├── context/                # Context management
│   ├── mcp_client.py      # MCP integration
│   ├── context_manager.py # Context retrieval
│   └── vectorstore.py     # Semantic search
├── memory/                 # Conversation memory
│   └── memory_store.py    # Memory management
└── utils/                  # Utilities
    ├── logger.py          # Logging
    ├── formatter.py       # Output formatting
    ├── parser.py          # Command parsing
    ├── nlp_parser.py      # NLP-based intent extraction
    ├── response_validator.py  # Anti-hallucination validation
    └── project_context.py # Project structure scanning
```

## Configuration

Edit `config.py` to customize:

- **LLM settings**: Model name, temperature, max tokens
- **Vector store**: Embedding model, chunk size
- **Memory**: Buffer size, persistence settings
- **Safety**: Allowed/blocked commands
- **NLP**: Enable/disable NLP parsing (`USE_NLP_PARSING`)
- **CLI**: Customize prompt and welcome message

## Advanced Features

### Fuzzy File Matching

The assistant intelligently finds files even with typos:

```bash
vertex> : read cor agnt py
# Finds and reads: agents/core_agent.py

vertex> : show cofig
# Finds and reads: config.py
```

### Multi-Directory Support

Work on multiple projects without restarting:

```bash
vertex> : cd c:\Users\username\projects\my-app
vertex> : scan for bugs
vertex> : cd ~/another-project
vertex> : analyze main.py
```

### Smart Content Generation

Distinguishes between literal content and AI-generated content:

```bash
# Generates AI content about the topic
vertex> : create test.py and write about API authentication

# Writes the literal text
vertex> : create note.txt with "remember to update docs"
```

### AST-based Bug Detection

Real code analysis using Python's AST parser:

- Detects syntax errors with line numbers
- Finds bare except clauses
- Identifies empty functions
- Spots undefined variables
- No hallucinations - only real issues!

## Requirements

- Python 3.8+
- Ollama with LLaMA 3 model
- Git (for git operations)
- spaCy with en_core_web_sm model (for NLP features)

## Safety Features

- Command whitelist/blacklist for safe execution
- Sandboxed Python code execution
- Backup creation before file edits
- Confirmation for dangerous operations

## License

MIT License - feel free to use and modify!
