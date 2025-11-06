"""Automated code analysis for bug detection."""
import ast
import os
from pathlib import Path
from typing import List, Dict, Any

from utils.logger import setup_logger

logger = setup_logger(__name__)


def analyze_python_file_for_bugs(file_path: str) -> List[str]:
    """Analyze a Python file for common issues."""
    issues = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            issues.append(f"SYNTAX ERROR at line {e.lineno}: {e.msg}")
            return issues

        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    issues.append(
                        f"Bare except clause at line {node.lineno} - catches all exceptions")

            if isinstance(node, ast.FunctionDef):
                if not node.body:
                    issues.append(
                        f"Empty function '{node.name}' at line {node.lineno}")

                has_return = any(isinstance(n, ast.Return)
                                 for n in ast.walk(node))
                if node.returns and not has_return and node.name != '__init__':
                    issues.append(
                        f"Function '{node.name}' at line {node.lineno} has return type hint but no return statement")

            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name not in content[content.find('import'):]:
                        issues.append(
                            f"Unused import '{alias.name}' at line {node.lineno}")

        return issues if issues else [f"No obvious issues found"]

    except Exception as e:
        return [f"Error analyzing file: {str(e)}"]


def analyze_all_project_files() -> str:
    """Analyze all Python files in the project."""
    exclude_dirs = {'venv', 'node_modules',
                    '.git', '__pycache__', 'dist', 'build'}

    results = []
    results.append("CODE ANALYSIS REPORT\n" + "="*50 + "\n")

    total_files = 0
    total_issues = 0

    for py_file in sorted(Path('.').rglob('*.py')):
        if any(excluded in py_file.parts for excluded in exclude_dirs):
            continue

        total_files += 1
        file_issues = analyze_python_file_for_bugs(str(py_file))

        results.append(f"\nFile: {py_file}")
        results.append("-" * 50)

        for issue in file_issues:
            if "No obvious issues" not in issue:
                total_issues += 1
            results.append(f"  • {issue}")

    results.append("\n" + "="*50)
    results.append(
        f"Summary: Analyzed {total_files} files, found {total_issues} potential issues")

    return "\n".join(results)


def get_analyzer_tools() -> List[Dict[str, Any]]:
    """Get code analysis tools."""
    return [
        {
            'name': 'analyze_all_files',
            'func': lambda x: analyze_all_project_files(),
            'description': 'Analyze all Python files for bugs and issues'
        },
        {
            'name': 'analyze_single_file',
            'func': lambda x: "\n".join(analyze_python_file_for_bugs(x)),
            'description': 'Analyze a single Python file for bugs. Input should be file path.'
        }
    ]
