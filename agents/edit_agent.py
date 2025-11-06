"""Agent specialized for code editing and refactoring."""
from typing import Dict, Any, Optional
from pathlib import Path
from langchain_community.llms import Ollama

from config import DEFAULT_MODEL, OLLAMA_BASE_URL
from tools.file_tools import read_file, write_file
from utils.logger import setup_logger

logger = setup_logger(__name__)


class EditAgent:
    """Agent for handling code editing and refactoring tasks."""

    def __init__(self):
        """Initialize the edit agent."""
        self.llm = Ollama(model=DEFAULT_MODEL, base_url=OLLAMA_BASE_URL)

    def edit_file(self, file_path: str, task: str, backup: bool = True) -> Dict[str, Any]:
        """
        Edit a file based on task description.

        Args:
            file_path: Path to file to edit
            task: Description of edits to make
            backup: Whether to create backup before editing

        Returns:
            Dictionary with edit results
        """
        try:
            original_content = read_file(file_path)
            if not original_content:
                return {
                    'success': False,
                    'error': f"Could not read file: {file_path}"
                }

            if backup:
                backup_path = f"{file_path}.backup"
                write_file(backup_path, original_content)
                logger.info(f"Created backup: {backup_path}")

            edit_prompt = f"""Edit the following code according to this task: {task}

Original code:
```
{original_content}
```

Provide the complete edited code. Only output the code, no explanations.

Edited code:"""

            edited_content = self.llm.invoke(edit_prompt)

            edited_content = self._clean_code_response(edited_content)

            write_file(file_path, edited_content)

            diff_summary = self._generate_diff_summary(
                original_content, edited_content)

            return {
                'success': True,
                'file_path': file_path,
                'diff_summary': diff_summary,
                'backup_path': backup_path if backup else None
            }

        except Exception as e:
            logger.error(f"Error editing file: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _clean_code_response(self, response: str) -> str:
        """Remove markdown code blocks from LLM response."""
        lines = response.strip().split('\n')

        if lines[0].startswith('```'):
            lines = lines[1:]

        if lines and lines[-1].startswith('```'):
            lines = lines[:-1]

        return '\n'.join(lines)

    def _generate_diff_summary(self, original: str, edited: str) -> str:
        """Generate a summary of changes."""
        prompt = f"""Summarize the changes made between these two code versions:

Original:
```
{original[:500]}...
```

Edited:
```
{edited[:500]}...
```

Provide a brief bullet-point summary of changes:"""

        try:
            summary = self.llm.invoke(prompt)
            return summary
        except Exception as e:
            logger.error(f"Failed to generate diff summary: {e}")
            return "Changes applied successfully."

    def refactor_code(self, file_path: str, refactor_type: str = "general") -> Dict[str, Any]:
        """
        Refactor code with specific patterns.

        Args:
            file_path: Path to file to refactor
            refactor_type: Type of refactoring (general, type_hints, docstrings, etc.)

        Returns:
            Dictionary with refactoring results
        """
        refactor_tasks = {
            'general': 'Improve code quality, readability, and follow best practices',
            'type_hints': 'Add comprehensive type hints',
            'docstrings': 'Add detailed docstrings to all functions and classes',
            'cleanup': 'Remove unused imports and variables, fix formatting',
            'optimize': 'Optimize performance where possible'
        }

        task = refactor_tasks.get(refactor_type, refactor_tasks['general'])
        return self.edit_file(file_path, task)
