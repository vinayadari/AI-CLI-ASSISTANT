"""Tools for code analysis and understanding."""
import ast
from pathlib import Path
from typing import List, Dict, Any
from langchain_core.tools import tool
from langchain_community.llms import Ollama

from config import DEFAULT_MODEL, OLLAMA_BASE_URL
from utils.logger import setup_logger

logger = setup_logger(__name__)


def analyze_python_file(file_path: str) -> Dict[str, Any]:
    """
    Analyze a Python file and extract structure.

    Args:
        file_path: Path to Python file

    Returns:
        Dictionary with file analysis
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        tree = ast.parse(content)

        functions = []
        classes = []
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append({
                    'name': node.name,
                    'line': node.lineno,
                    'args': [arg.arg for arg in node.args.args]
                })
            elif isinstance(node, ast.ClassDef):
                classes.append({
                    'name': node.name,
                    'line': node.lineno,
                    'methods': [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                })
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                if isinstance(node, ast.Import):
                    imports.extend([alias.name for alias in node.names])
                else:
                    imports.append(node.module)

        return {
            'file_path': file_path,
            'functions': functions,
            'classes': classes,
            'imports': list(set(imports)),
            'lines': len(content.split('\n'))
        }

    except Exception as e:
        logger.error(f"Error analyzing file {file_path}: {e}")
        return {'error': str(e)}


def explain_code(code_or_file: str) -> str:
    """
    Explain what a piece of code does.

    Args:
        code_or_file: Code snippet or file path

    Returns:
        Explanation of the code
    """
    llm = Ollama(model=DEFAULT_MODEL, base_url=OLLAMA_BASE_URL)

    if Path(code_or_file).exists():
        with open(code_or_file, 'r', encoding='utf-8') as f:
            code = f.read()
    else:
        code = code_or_file

    prompt = f"""Explain what this code does in clear, simple terms:

```
{code}
```

Explanation:"""

    try:
        explanation = llm.invoke(prompt)
        return explanation
    except Exception as e:
        logger.error(f"Error explaining code: {e}")
        return f"Error: {str(e)}"


def summarize_function(file_path: str, function_name: str) -> str:
    """
    Summarize what a specific function does.

    Args:
        file_path: Path to file containing the function
        function_name: Name of function to summarize

    Returns:
        Summary of the function
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        tree = ast.parse(content)

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == function_name:
                lines = content.split('\n')
                func_lines = lines[node.lineno-1:node.end_lineno]
                func_source = '\n'.join(func_lines)

                return explain_code(func_source)

        return f"Function '{function_name}' not found in {file_path}"

    except Exception as e:
        logger.error(f"Error summarizing function: {e}")
        return f"Error: {str(e)}"


def find_functions_in_file(file_path: str) -> str:
    """
    List all functions in a file.

    Args:
        file_path: Path to file

    Returns:
        List of functions with signatures
    """
    analysis = analyze_python_file(file_path)

    if 'error' in analysis:
        return f"Error: {analysis['error']}"

    if not analysis['functions']:
        return "No functions found in file."

    result = f"Functions in {file_path}:\n\n"
    for func in analysis['functions']:
        args = ', '.join(func['args'])
        result += f"- {func['name']}({args}) [line {func['line']}]\n"

    return result


def get_code_tools() -> List[Dict[str, Any]]:
    """Get list of code analysis tools."""
    return [
        {
            'name': 'analyze_python_file',
            'func': analyze_python_file,
            'description': 'Analyze a Python file and extract its structure (functions, classes, imports). Input should be a file path.'
        },
        {
            'name': 'explain_code',
            'func': explain_code,
            'description': 'Explain what a piece of code or file does. Input can be code snippet or file path.'
        },
        {
            'name': 'summarize_function',
            'func': lambda x: summarize_function(*x.split(',')),
            'description': 'Summarize a specific function. Input should be file_path,function_name.'
        },
        {
            'name': 'find_functions',
            'func': find_functions_in_file,
            'description': 'List all functions in a file. Input should be a file path.'
        }
    ]
