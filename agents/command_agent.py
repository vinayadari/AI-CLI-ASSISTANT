"""Agent specialized for command execution."""
from typing import List, Dict, Any
from langchain_community.llms import Ollama

from config import DEFAULT_MODEL, OLLAMA_BASE_URL, SAFE_COMMANDS, BLOCKED_COMMANDS
from tools.terminal_tools import execute_command
from utils.logger import setup_logger

logger = setup_logger(__name__)


class CommandAgent:
    """Agent for handling CLI command execution with safety checks."""

    def __init__(self):
        """Initialize the command agent."""
        self.llm = Ollama(model=DEFAULT_MODEL, base_url=OLLAMA_BASE_URL)

    def is_safe_command(self, command: str) -> tuple[bool, str]:
        """
        Check if a command is safe to execute.

        Args:
            command: Command string to check

        Returns:
            Tuple of (is_safe, reason)
        """
        for blocked in BLOCKED_COMMANDS:
            if blocked.lower() in command.lower():
                return False, f"Command contains blocked pattern: {blocked}"

        return True, "Command appears safe"

    def execute_with_analysis(self, command: str) -> Dict[str, Any]:
        """
        Execute command and provide AI analysis of results.

        Args:
            command: Command to execute

        Returns:
            Dictionary with execution results and analysis
        """
        is_safe, reason = self.is_safe_command(command)
        if not is_safe:
            logger.warning(f"Blocked unsafe command: {command}")
            return {
                'success': False,
                'output': '',
                'error': reason,
                'analysis': 'Command blocked for safety reasons.'
            }

        result = execute_command(command)

        analysis_prompt = f"""Analyze the following command execution:

Command: {command}
Exit Code: {result.get('exit_code', 'N/A')}
Output: {result.get('output', '')}
Error: {result.get('error', '')}

Provide a brief analysis of what happened and any issues or recommendations."""

        try:
            analysis = self.llm.invoke(analysis_prompt)
        except Exception as e:
            logger.error(f"Failed to analyze command output: {e}")
            analysis = "Unable to provide analysis."

        return {
            'success': result.get('exit_code') == 0,
            'output': result.get('output', ''),
            'error': result.get('error', ''),
            'analysis': analysis
        }

    def suggest_command(self, task_description: str) -> str:
        """
        Suggest a command based on task description.

        Args:
            task_description: What the user wants to do

        Returns:
            Suggested command string
        """
        prompt = f"""Given this task: "{task_description}"

Suggest a single, safe command-line command to accomplish this task.
Only respond with the command itself, no explanation.

Command:"""

        try:
            command = self.llm.invoke(prompt).strip()
            return command
        except Exception as e:
            logger.error(f"Failed to suggest command: {e}")
            return ""
