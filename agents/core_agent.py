"""Core agent for orchestrating tasks and conversations."""
from typing import Dict, Any
from pathlib import Path
from langchain_core.prompts import PromptTemplate
from langchain_community.llms import Ollama

from config import DEFAULT_MODEL, OLLAMA_BASE_URL, TEMPERATURE, MAX_TOKENS, USE_NLP_PARSING
from tools.code_tools import get_code_tools
from tools.file_tools import get_file_tools
from tools.terminal_tools import get_terminal_tools
from tools.git_tools import get_git_tools
from tools.pdf_tools import get_pdf_tools
from tools.code_analyzer import get_analyzer_tools
from memory.memory_store import MemoryStore
from context.context_manager import ContextManager
from utils.logger import setup_logger
from utils.project_context import get_project_context
from utils.response_validator import validate_llm_response
from utils.nlp_parser import NLPParser

logger = setup_logger(__name__)


class CoreAgent:
    """Main conversational agent that routes tasks to specialized agents."""

    def __init__(self):
        """Initialize the core agent."""
        self.llm = self._initialize_llm()
        self.memory = MemoryStore()
        self.context_manager = ContextManager()
        self.tools = self._load_tools()
        self.working_directory = Path.cwd()
        self.nlp_parser = NLPParser() if USE_NLP_PARSING else None
        self._try_initialize_vectorstore()

    def _initialize_llm(self) -> Ollama:
        """Initialize the LLM."""
        try:
            llm = Ollama(
                model=DEFAULT_MODEL,
                base_url=OLLAMA_BASE_URL,
                temperature=TEMPERATURE,
                num_predict=MAX_TOKENS
            )
            logger.info(f"LLM initialized: {DEFAULT_MODEL}")
            return llm
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            raise

    def _load_tools(self) -> list:
        """Load all available tools."""
        tools = []
        tools.extend(get_code_tools())
        tools.extend(get_file_tools())
        tools.extend(get_terminal_tools())
        tools.extend(get_git_tools())
        tools.extend(get_pdf_tools())
        tools.extend(get_analyzer_tools())
        logger.info(f"Loaded {len(tools)} tools")
        return tools

    def _try_initialize_vectorstore(self):
        """Try to initialize vector store if possible."""
        try:
            if self.context_manager.vectorstore.vectorstore is None:
                from pathlib import Path
                exclude = {'venv', 'node_modules', '.git', '__pycache__'}
                py_files = [f for f in Path('.').rglob(
                    '*.py') if not any(e in f.parts for e in exclude)]

                if py_files and len(py_files) < 100:
                    self.context_manager.vectorstore.index_directory(
                        '.', file_patterns=['*.py'])
        except Exception:
            pass

    def _execute_tool(self, tool_name: str, tool_input: str) -> str:
        """Execute a specific tool."""
        for tool in self.tools:
            if tool['name'] == tool_name:
                try:
                    result = tool['func'](tool_input)

                    # Special handling for execute_command which returns a dict
                    if tool_name == 'execute_command' and isinstance(result, dict):
                        if result['exit_code'] == 0:
                            output = result['output'].strip()
                            return output if output else "✅ Command executed successfully"
                        else:
                            error = result['error'].strip()
                            return f"❌ Command failed:\n{error}" if error else "❌ Command failed"

                    return str(result)
                except Exception as e:
                    return f"Error executing {tool_name}: {str(e)}"
        return f"Tool '{tool_name}' not found"

    def _detect_and_execute_tools(self, user_input: str) -> str:
        """Minimal tool detection - let LLM handle most of it."""
        user_lower = user_input.lower().strip()

        # Only handle essential system commands that need instant response
        if user_lower == 'pwd' or 'where am i' in user_lower:
            return f"📁 Current directory: {self.working_directory}"

        if 'cd ' in user_lower or 'change directory' in user_lower:
            import re
            import os
            path_match = re.search(
                r'(?:cd|change directory to|go to)\s+(.+)$', user_input, re.IGNORECASE)
            if path_match:
                new_path = path_match.group(1).strip().strip('"\'')
                try:
                    from pathlib import Path
                    new_path = Path(new_path).expanduser().resolve()
                    if new_path.exists() and new_path.is_dir():
                        os.chdir(new_path)
                        self.working_directory = new_path
                        return f"✅ Changed directory to: {new_path}\n\nYou can now work with files in this directory."
                    else:
                        return f"❌ Error: Directory '{new_path}' does not exist"
                except Exception as e:
                    return f"❌ Error changing directory: {str(e)}"

        # Direct terminal commands
        terminal_commands = ['cls', 'clear', 'dir', 'ls',
                             'whoami', 'date', 'time', 'mkdir', 'rmdir', 'touch']
        if (user_lower in terminal_commands or
                user_lower.startswith(('mkdir ', 'rmdir ', 'touch ', 'mv ', 'cp ', 'move ', 'copy ', 'echo ', 'cat ', 'type ', 'git '))):
            logger.info(f"Executing terminal command: {user_input}")
            return self._execute_tool('execute_command', user_input)

        # Everything else goes to LLM with tool access
        return ''

    def process(self, user_input: str) -> str:
        """Process user input and return response."""
        try:
            # Handle None input gracefully
            if user_input is None:
                return "Please provide a valid command."

            logger.info(f"Processing: {user_input}")

            tool_result = self._detect_and_execute_tools(user_input)
            if tool_result:
                return tool_result

            context = self.context_manager.get_context(user_input)

            if context:
                enhanced_input = f"{user_input}\n\nRelevant context:\n{context}"
            else:
                enhanced_input = user_input

            history = self.memory.get_history(n=5)
            history_text = "\n".join(
                [f"User: {h['input']}\nAI: {h['output']}" for h in history])

            project_context = get_project_context()

            full_prompt = f"""{project_context}

You are Vertex, an intelligent AI coding assistant with FULL access to this project and powerful tools.

## Available Tools & Capabilities:

### File Operations:
- **read_file(path)** - Read any code file (supports fuzzy matching, e.g., "cor agnt" → core_agent.py)
- **create_file(path|content)** - Create files with content
- **write_file(path|content)** - Update existing files
- **list_files(dir)** - List directory contents
- **explain_code(path)** - Explain code in a file

### Code Analysis:
- **analyze_python_file(path)** - AST-based bug detection (syntax errors, bare excepts, empty functions)
- **analyze_all_files()** - Scan entire project for bugs
- Real code analysis - NO HALLUCINATIONS, only report actual issues

### Terminal & Git:
- **execute_command(cmd)** - Run any shell command
- **git_status()**, **git_log()**, **git_diff()** - Git operations

### PDF Operations:
- **read_pdf(path)** - Extract text from PDFs
- **search_pdf(path|term)** - Search within PDFs

### Advanced Features:
- **Line counting** - Calculate LOC across project (exclude node_modules, venv, etc.)
- **Fuzzy file search** - Find files even with typos
- **Multi-language support** - .py, .js, .ts, .java, .cpp, .go, .rs, etc.

## Instructions:

1. **Understand the Request** - Figure out what the user actually wants
2. **Use Tools Intelligently** - Call the right tool(s) to fulfill the request
3. **Be Conversational** - Respond naturally, don't just spit out data
4. **For queries like:**
   - "how many lines of code" → Count all code files, show breakdown by language
   - "read X file" → Use read_file with fuzzy matching
   - "scan for bugs" → Use analyze_all_files
   - "list files" → Use list_files
   - "explain how X works" → Read relevant files and explain
5. **Never make up file contents** - Always use read_file first
6. **Be helpful and accurate** - If you need to read files to answer, do it

Previous conversation:
{history_text}

User request: {enhanced_input}

Respond naturally and helpfully:"""

            response = self.llm.invoke(full_prompt)

            validated_response = validate_llm_response(response, user_input)

            self.memory.add_interaction(user_input, validated_response)

            return validated_response

        except Exception as e:
            logger.error(f"Error in agent processing: {e}")
            return f"I encountered an error: {str(e)}"

    def reset(self):
        """Reset the agent's memory."""
        self.memory.clear()
        logger.info("Agent memory cleared")
