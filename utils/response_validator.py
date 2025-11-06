"""Response validation to prevent hallucinations."""
from pathlib import Path
from typing import Dict, List
import re

from utils.logger import setup_logger

logger = setup_logger(__name__)


def get_actual_project_files() -> Dict[str, List[str]]:
    """Get actual files in the project."""
    exclude_dirs = {'venv', 'node_modules',
                    '.git', '__pycache__', 'dist', 'build'}

    files = {
        'python': [],
        'all': []
    }

    for file_path in Path('.').rglob('*'):
        if any(excluded in file_path.parts for excluded in exclude_dirs):
            continue
        if file_path.is_file():
            files['all'].append(str(file_path))
            if file_path.suffix == '.py':
                files['python'].append(str(file_path))

    return files


def validate_llm_response(response: str, user_query: str) -> str:
    """Validate LLM response and flag hallucinations."""
    actual_files = get_actual_project_files()

    mentioned_files = re.findall(r'([a-zA-Z_][a-zA-Z0-9_]*\.py)', response)
    mentioned_functions = re.findall(r'([a-zA-Z_][a-zA-Z0-9_]*)\(\)', response)

    warnings = []

    for file in mentioned_files:
        file_exists = any(file in str(f) for f in actual_files['all'])
        if not file_exists:
            warnings.append(
                f"⚠️ File '{file}' mentioned but not found in project")
            logger.warning(f"Hallucination detected: {file}")

    if warnings:
        validation_note = "\n\n" + "="*50 + "\n"
        validation_note += "VALIDATION WARNINGS:\n"
        for w in warnings:
            validation_note += f"{w}\n"
        validation_note += "="*50

        return response + validation_note

    return response


def get_validation_stats() -> str:
    """Get statistics about project files for validation."""
    files = get_actual_project_files()

    return f"""
PROJECT FILE STATS (for validation):
- Total Python files: {len(files['python'])}
- Total files: {len(files['all'])}

Python files:
{chr(10).join([f'  - {f}' for f in sorted(files['python'])[:20]])}
{'  ... and more' if len(files['python']) > 20 else ''}
"""
