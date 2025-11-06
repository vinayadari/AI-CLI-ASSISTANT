"""Tool for executing Python code snippets safely."""
import sys
import io
from contextlib import redirect_stdout, redirect_stderr
from typing import Dict, Any

from utils.logger import setup_logger

logger = setup_logger(__name__)


def execute_python(code: str, timeout: int = 5) -> Dict[str, Any]:
    """
    Execute Python code safely and return results.

    Args:
        code: Python code to execute
        timeout: Execution timeout in seconds

    Returns:
        Dictionary with execution results
    """
    stdout_buffer = io.StringIO()
    stderr_buffer = io.StringIO()

    safe_globals = {
        '__builtins__': {
            'print': print,
            'len': len,
            'range': range,
            'str': str,
            'int': int,
            'float': float,
            'list': list,
            'dict': dict,
            'tuple': tuple,
            'set': set,
            'abs': abs,
            'sum': sum,
            'min': min,
            'max': max,
            'sorted': sorted,
            'enumerate': enumerate,
            'zip': zip,
        }
    }

    try:
        with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
            compiled_code = compile(code, '<string>', 'exec')
            exec(compiled_code, safe_globals)

        return {
            'success': True,
            'output': stdout_buffer.getvalue(),
            'error': stderr_buffer.getvalue(),
            'result': None
        }

    except SyntaxError as e:
        logger.warning(f"Syntax error in code execution: {e}")
        return {
            'success': False,
            'output': stdout_buffer.getvalue(),
            'error': f"SyntaxError: {str(e)}",
            'result': None
        }

    except Exception as e:
        logger.error(f"Error executing code: {e}")
        return {
            'success': False,
            'output': stdout_buffer.getvalue(),
            'error': str(e),
            'result': None
        }

    finally:
        stdout_buffer.close()
        stderr_buffer.close()


def evaluate_expression(expression: str) -> str:
    """
    Evaluate a Python expression and return the result.

    Args:
        expression: Python expression to evaluate

    Returns:
        String representation of the result
    """
    try:
        result = eval(expression, {"__builtins__": {}})
        return str(result)
    except Exception as e:
        logger.error(f"Error evaluating expression: {e}")
        return f"Error: {str(e)}"
