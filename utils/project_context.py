"""Generate project context for LLM."""
from pathlib import Path
from typing import List, Dict


def get_project_structure() -> str:
    """Get a summary of the project structure."""
    exclude_dirs = {'venv', 'node_modules', '.git',
                    '__pycache__', 'dist', 'build', 'data'}

    structure = {
        'agents': [],
        'tools': [],
        'context': [],
        'memory': [],
        'utils': [],
        'root': []
    }

    for py_file in Path('.').rglob('*.py'):
        if any(excluded in py_file.parts for excluded in exclude_dirs):
            continue

        if 'agents' in py_file.parts:
            structure['agents'].append(py_file.name)
        elif 'tools' in py_file.parts:
            structure['tools'].append(py_file.name)
        elif 'context' in py_file.parts:
            structure['context'].append(py_file.name)
        elif 'memory' in py_file.parts:
            structure['memory'].append(py_file.name)
        elif 'utils' in py_file.parts:
            structure['utils'].append(py_file.name)
        elif len(py_file.parts) == 1:
            structure['root'].append(py_file.name)

    result = "PROJECT STRUCTURE:\n"
    for category, files in structure.items():
        if files:
            result += f"\n{category.upper()}:\n"
            for f in sorted(files):
                result += f"  - {f}\n"

    return result


def get_file_summaries() -> str:
    """Get brief summaries of key files."""
    key_files = {
        'main.py': 'Entry point - starts the CLI',
        'cli.py': 'CLI interface with Rich formatting',
        'config.py': 'Configuration settings',
        'agents/core_agent.py': 'Main agent - routes requests and executes tools',
        'agents/edit_agent.py': 'Handles code editing and refactoring',
        'agents/command_agent.py': 'Executes terminal commands safely',
        'tools/file_tools.py': 'File operations (read, write, list, search) with fuzzy matching',
        'tools/code_tools.py': 'Code analysis (parse Python, explain code)',
        'tools/pdf_tools.py': 'PDF reading and searching',
        'tools/git_tools.py': 'Git operations',
        'tools/terminal_tools.py': 'Safe command execution',
        'context/vectorstore.py': 'FAISS vector store for semantic search',
        'context/context_manager.py': 'Manages code context',
        'memory/memory_store.py': 'JSON-based conversation memory',
    }

    result = "\nKEY FILES:\n"
    for file, desc in key_files.items():
        result += f"  {file}: {desc}\n"

    return result


def get_project_context() -> str:
    """Get complete project context for LLM."""
    context = """
AI CLI ASSISTANT PROJECT CONTEXT

TECH STACK:
- LLM: LLaMA 3 via Ollama
- Framework: LangChain 1.0
- Vector Store: FAISS (not initialized)
- Memory: JSON-based conversation history
- CLI: Rich library for formatting

ARCHITECTURE:
- Multi-agent system (CoreAgent, EditAgent, CommandAgent)
- Tool-based execution (22 tools total)
- Fuzzy file matching with path depth scoring
- Smart keyword detection for tool routing

CAPABILITIES:
- Read/write files with intelligent fuzzy matching
- Analyze Python code (AST parsing)
- Execute safe terminal commands
- Git operations
- PDF reading and searching
- Code explanation
- File listing and search

"""

    context += get_project_structure()
    context += get_file_summaries()

    return context
