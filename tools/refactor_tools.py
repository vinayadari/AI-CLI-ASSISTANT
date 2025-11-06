"""Code generation and refactoring tools."""
import ast
import re
from pathlib import Path
from typing import List, Dict, Any
from utils.logger import setup_logger

logger = setup_logger(__name__)


def generate_unit_tests(file_path: str) -> str:
    """Generate unit tests for a Python file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        
        functions = []
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not node.name.startswith('_'):
                    functions.append({
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'line': node.lineno
                    })
            elif isinstance(node, ast.ClassDef):
                methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                classes.append({'name': node.name, 'methods': methods})
        
        test_template = f"""\"\"\"Unit tests for {Path(file_path).name}\"\"\"
import unittest
from {Path(file_path).stem} import *


class Test{Path(file_path).stem.title().replace('_', '')}(unittest.TestCase):
    
    def setUp(self):
        \"\"\"Set up test fixtures.\"\"\"
        pass
    
    def tearDown(self):
        \"\"\"Clean up after tests.\"\"\"
        pass
"""
        
        for func in functions[:5]:  # Limit to 5 functions
            test_template += f"""
    def test_{func['name']}(self):
        \"\"\"Test {func['name']} function.\"\"\"
        # TODO: Implement test
        # result = {func['name']}({', '.join(['None'] * len(func['args']))})
        # self.assertIsNotNone(result)
        pass
"""
        
        for cls in classes[:3]:  # Limit to 3 classes
            for method in cls['methods'][:3]:
                test_template += f"""
    def test_{cls['name'].lower()}_{method}(self):
        \"\"\"Test {cls['name']}.{method} method.\"\"\"
        # TODO: Implement test
        # obj = {cls['name']}()
        # result = obj.{method}()
        # self.assertIsNotNone(result)
        pass
"""
        
        test_template += """

if __name__ == '__main__':
    unittest.main()
"""
        
        return f"Generated unit tests:\\n\\n{test_template}"
        
    except Exception as e:
        return f"Error generating tests: {str(e)}"


def add_type_hints(file_path: str) -> str:
    """Suggest type hints for a Python file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        suggestions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not any(isinstance(a, ast.arg) for a in node.args.args if a.annotation):
                    args = [arg.arg for arg in node.args.args]
                    suggestions.append(f"Line {node.lineno}: Add type hints to function '{node.name}({', '.join(args)})'")
        
        return "Type hint suggestions:\\n" + "\\n".join(suggestions) if suggestions else "All functions have type hints!"
        
    except Exception as e:
        return f"Error analyzing file: {str(e)}"


def add_docstrings(file_path: str) -> str:
    """Generate docstrings for functions/classes."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        missing = []
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                if not ast.get_docstring(node):
                    missing.append(f"Line {node.lineno}: {node.__class__.__name__} '{node.name}' needs docstring")
        
        return "Missing docstrings:\\n" + "\\n".join(missing) if missing else "All items have docstrings!"
        
    except Exception as e:
        return f"Error: {str(e)}"


def find_todos(directory: str = '.') -> str:
    """Find all TODO comments in codebase."""
    todos = []
    
    for file_path in Path(directory).rglob('*.py'):
        if any(x in str(file_path) for x in ['venv', 'node_modules', '__pycache__']):
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    if 'TODO' in line or 'FIXME' in line:
                        todos.append(f"{file_path}:{i} - {line.strip()}")
        except Exception:
            pass
    
    return "\\n".join(todos) if todos else "No TODOs found!"


def get_refactor_tools() -> List[Dict[str, Any]]:
    """Get list of refactoring tools."""
    return [
        {
            'name': 'generate_tests',
            'func': generate_unit_tests,
            'description': 'Generate unit tests for a Python file'
        },
        {
            'name': 'add_type_hints',
            'func': add_type_hints,
            'description': 'Suggest type hints for functions'
        },
        {
            'name': 'add_docstrings',
            'func': add_docstrings,
            'description': 'Find missing docstrings'
        },
        {
            'name': 'find_todos',
            'func': lambda x: find_todos(x if x else '.'),
            'description': 'Find TODO/FIXME comments in codebase'
        }
    ]
