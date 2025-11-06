"""Tools for terminal command execution."""
import subprocess
import shlex
import platform
from typing import Dict, Any, List

from config import SAFE_COMMANDS, BLOCKED_COMMANDS
from utils.logger import setup_logger

logger = setup_logger(__name__)


def execute_command(command: str, timeout: int = 30) -> Dict[str, Any]:
    """
    Execute a shell command safely.

    Args:
        command: Command to execute
        timeout: Timeout in seconds

    Returns:
        Dictionary with command results
    """
    try:
        for blocked in BLOCKED_COMMANDS:
            if blocked.lower() in command.lower():
                logger.warning(f"Blocked dangerous command: {command}")
                return {
                    'exit_code': -1,
                    'output': '',
                    'error': f'Command blocked for safety: contains "{blocked}"'
                }

        logger.info(f"Executing command: {command}")

        if platform.system() == 'Windows':
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )
        else:
            result = subprocess.run(
                shlex.split(command),
                capture_output=True,
                text=True,
                timeout=timeout
            )

        return {
            'exit_code': result.returncode,
            'output': result.stdout,
            'error': result.stderr
        }

    except subprocess.TimeoutExpired:
        logger.error(f"Command timed out: {command}")
        return {
            'exit_code': -1,
            'output': '',
            'error': f'Command timed out after {timeout} seconds'
        }
    except Exception as e:
        logger.error(f"Error executing command: {e}")
        return {
            'exit_code': -1,
            'output': '',
            'error': str(e)
        }


def run_python_script(script_path: str, args: str = "") -> str:
    """
    Run a Python script.

    Args:
        script_path: Path to Python script
        args: Command line arguments

    Returns:
        Script output
    """
    command = f"python {script_path} {args}".strip()
    result = execute_command(command)

    if result['exit_code'] == 0:
        return result['output']
    else:
        return f"Error:\n{result['error']}"


def run_tests(test_path: str = "tests/", framework: str = "pytest") -> str:
    """
    Run tests using specified framework.

    Args:
        test_path: Path to tests
        framework: Test framework (pytest, unittest, etc.)

    Returns:
        Test results
    """
    if framework == "pytest":
        command = f"pytest {test_path} -v"
    elif framework == "unittest":
        command = f"python -m unittest discover {test_path}"
    else:
        return f"Unsupported test framework: {framework}"

    result = execute_command(command, timeout=60)

    output = f"Test Results:\n\n"
    output += f"Exit Code: {result['exit_code']}\n\n"
    output += result['output']

    if result['error']:
        output += f"\n\nErrors:\n{result['error']}"

    return output


def check_dependencies() -> str:
    """
    Check installed Python packages.

    Returns:
        List of installed packages
    """
    result = execute_command("pip list")

    if result['exit_code'] == 0:
        return result['output']
    else:
        return f"Error checking dependencies: {result['error']}"


def get_terminal_tools() -> List[Dict[str, Any]]:
    """Get list of terminal execution tools."""
    return [
        {
            'name': 'execute_command',
            'func': execute_command,
            'description': 'Execute a shell command safely. Input should be the command string.'
        },
        {
            'name': 'run_python',
            'func': lambda x: run_python_script(
                *x.split('|')) if '|' in x else run_python_script(x),
            'description': 'Run a Python script. Input should be script_path or script_path|args.'
        },
        {
            'name': 'run_tests',
            'func': lambda x: run_tests(
                *x.split(',')) if ',' in x else run_tests(x),
            'description': 'Run tests. Input can be test_path or test_path,framework.'
        },
        {
            'name': 'check_dependencies',
            'func': lambda x: check_dependencies(),
            'description': 'Check installed Python packages. No input needed.'
        }
    ]
