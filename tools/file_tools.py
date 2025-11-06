"""Tools for file operations."""
import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from difflib import get_close_matches

from utils.logger import setup_logger

logger = setup_logger(__name__)


def find_similar_files(target_file: str, search_dirs: List[str] = ['.', 'agents', 'tools', 'context', 'memory', 'utils']) -> Optional[str]:
    """
    Find files with similar names using fuzzy matching.

    Args:
        target_file: The filename to search for
        search_dirs: Directories to search in

    Returns:
        Path to best matching file, or None
    """
    file_map = {}  # Maps filenames to their full paths
    exclude_dirs = {'venv', 'node_modules', '.git',
                    '__pycache__', '.venv', 'dist', 'build'}

    for search_dir in search_dirs:
        try:
            path = Path(search_dir)
            if path.exists():
                for file_path in path.rglob('*'):
                    if any(excluded in file_path.parts for excluded in exclude_dirs):
                        continue

                    if file_path.is_file():
                        full_path = str(file_path).replace('\\', '/')
                        file_map[full_path] = full_path
                        file_map[file_path.name] = full_path
                        try:
                            rel_path = str(file_path.relative_to('.'))
                            file_map[rel_path.replace('\\', '/')] = full_path
                        except ValueError:
                            pass
        except Exception:
            continue

    if target_file in file_map:
        return file_map[target_file]

    all_keys = list(file_map.keys())
    matches = get_close_matches(target_file, all_keys, n=3, cutoff=0.6)

    if matches:
        best_match = None
        best_score = 0

        for match in matches:
            full_path = file_map[match]
            depth = full_path.count('/')
            similarity = len(set(target_file.lower()) & set(
                match.lower())) / max(len(target_file), len(match))
            score = similarity * (1.0 / (depth + 1))  # Penalize deep paths

            if score > best_score:
                best_score = score
                best_match = full_path

        if best_match:
            return best_match

    target_lower = target_file.lower()
    for key, full_path in file_map.items():
        if full_path.count('/') > 3:
            continue

        key_lower = key.lower()
        if target_lower in key_lower or key_lower.endswith(target_lower):
            return full_path

    return None


def read_file(file_path: str) -> str:
    """
    Read contents of a file with smart file detection.

    Args:
        file_path: Path to file

    Returns:
        File contents
    """
    try:
        if Path(file_path).exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            logger.info(f"Read file: {file_path}")
            return content

        similar = find_similar_files(file_path)
        if similar:
            logger.info(
                f"File '{file_path}' not found, using similar file: {similar}")
            with open(similar, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"[Note: Reading '{similar}' (closest match to '{file_path}')]\n\n{content}"

        return f"Error: File '{file_path}' not found. No similar files detected."

    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        return f"Error: {str(e)}"


def write_file(file_path: str, content: str) -> str:
    """
    Write content to a file.

    Args:
        file_path: Path to file
        content: Content to write

    Returns:
        Success message
    """
    try:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Wrote file: {file_path}")
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        logger.error(f"Error writing file {file_path}: {e}")
        return f"Error: {str(e)}"


def list_files(directory: str = ".", pattern: str = "*") -> str:
    """
    List files in a directory.

    Args:
        directory: Directory to list
        pattern: Glob pattern for filtering

    Returns:
        List of files
    """
    try:
        path = Path(directory)
        files = list(path.glob(pattern))

        if not files:
            return f"No files found matching '{pattern}' in {directory}"

        result = f"Files in {directory}:\n\n"
        for file in sorted(files):
            if file.is_file():
                size = file.stat().st_size
                result += f"- {file.name} ({size} bytes)\n"
            elif file.is_dir():
                result += f"- {file.name}/ (directory)\n"

        return result
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        return f"Error: {str(e)}"


def search_in_files(directory: str, search_term: str, file_pattern: str = "*.py") -> str:
    """
    Search for a term in files.

    Args:
        directory: Directory to search in
        search_term: Term to search for
        file_pattern: File pattern to match

    Returns:
        Search results
    """
    try:
        path = Path(directory)
        results = []

        for file_path in path.rglob(file_pattern):
            if file_path.is_file():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        for line_num, line in enumerate(f, 1):
                            if search_term.lower() in line.lower():
                                results.append({
                                    'file': str(file_path),
                                    'line': line_num,
                                    'content': line.strip()
                                })
                except Exception:
                    continue

        if not results:
            return f"No matches found for '{search_term}'"

        output = f"Found {len(results)} matches for '{search_term}':\n\n"
        for r in results[:20]:  # Limit to first 20 results
            output += f"{r['file']}:{r['line']}: {r['content']}\n"

        if len(results) > 20:
            output += f"\n... and {len(results) - 20} more matches"

        return output
    except Exception as e:
        logger.error(f"Error searching files: {e}")
        return f"Error: {str(e)}"


def create_file(file_path: str, content: str = "") -> str:
    """
    Create a new file.

    Args:
        file_path: Path for new file
        content: Initial content

    Returns:
        Success message
    """
    if Path(file_path).exists():
        return f"File {file_path} already exists. Use write_file to overwrite."

    return write_file(file_path, content)


def get_file_tools() -> List[Dict[str, Any]]:
    """Get list of file operation tools."""
    return [
        {
            'name': 'read_file',
            'func': read_file,
            'description': 'Read the contents of a file. Input should be a file path.'
        },
        {
            'name': 'write_file',
            'func': lambda x: write_file(*x.split('|', 1)),
            'description': 'Write content to a file. Input should be file_path|content.'
        },
        {
            'name': 'list_files',
            'func': lambda x: list_files(
                *x.split(',')) if ',' in x else list_files(x),
            'description': 'List files in a directory. Input can be directory or directory,pattern.'
        },
        {
            'name': 'search_files',
            'func': lambda x: search_in_files(*x.split(',')),
            'description': 'Search for text in files. Input should be directory,search_term,pattern.'
        },
        {
            'name': 'create_file',
            'func': lambda x: create_file(
                *x.split('|', 1)) if '|' in x else create_file(x),
            'description': 'Create a new file. Input should be file_path or file_path|content.'
        }
    ]
