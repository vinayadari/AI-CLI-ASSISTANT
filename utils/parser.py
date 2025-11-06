"""Command parser for CLI input."""
import re
from typing import Dict, Any, List


def parse_command(user_input: str) -> Dict[str, Any]:
    """
    Parse user command into structured format.

    Args:
        user_input: Raw user input

    Returns:
        Parsed command dictionary
    """
    user_input = user_input.strip()

    if user_input.lower() in ['help', 'h', '?']:
        return {'type': 'help'}

    if user_input.lower() in ['exit', 'quit', 'q']:
        return {'type': 'exit'}

    if user_input.lower() in ['clear', 'cls']:
        return {'type': 'clear'}

    if user_input.lower().startswith('ai '):
        return parse_ai_command(user_input[3:])

    return {
        'type': 'ai',
        'subtype': 'chat',
        'text': user_input
    }


def parse_ai_command(command: str) -> Dict[str, Any]:
    """
    Parse AI-specific commands.

    Args:
        command: AI command string (without 'ai' prefix)

    Returns:
        Parsed command dictionary
    """
    command = command.strip()
    parts = command.split(maxsplit=1)

    if not parts:
        return {'type': 'ai', 'subtype': 'chat', 'text': ''}

    action = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ''

    if action == 'explain':
        return {
            'type': 'ai',
            'subtype': 'explain',
            'file': args
        }

    elif action == 'edit':
        file_path, task = parse_edit_command(args)
        return {
            'type': 'ai',
            'subtype': 'edit',
            'file': file_path,
            'task': task
        }

    elif action == 'run':
        cmd = extract_quoted_text(args)
        return {
            'type': 'ai',
            'subtype': 'run',
            'command': cmd or args
        }

    elif action == 'commit':
        message = extract_quoted_text(args)
        return {
            'type': 'ai',
            'subtype': 'commit',
            'message': message or args
        }

    elif action == 'test':
        return {
            'type': 'ai',
            'subtype': 'test',
            'path': args or 'tests/'
        }

    elif action == 'chat':
        return {
            'type': 'ai',
            'subtype': 'chat',
            'text': args
        }

    else:
        return {
            'type': 'ai',
            'subtype': 'chat',
            'text': command
        }


def parse_edit_command(args: str) -> tuple:
    """
    Parse edit command arguments.

    Args:
        args: Edit command arguments

    Returns:
        Tuple of (file_path, task_description)
    """
    task_match = re.search(r'--task\s+["\'](.+?)["\']|--task\s+(\S+)', args)

    if task_match:
        task = task_match.group(1) or task_match.group(2)
        file_path = args[:task_match.start()].strip()
    else:
        parts = args.split(maxsplit=1)
        file_path = parts[0] if parts else ''
        task = parts[1] if len(parts) > 1 else ''

    return file_path, task


def extract_quoted_text(text: str) -> str:
    """
    Extract text from quotes.

    Args:
        text: Text possibly containing quoted string

    Returns:
        Extracted text or empty string
    """
    match = re.search(r'["\'](.+?)["\']', text)
    if match:
        return match.group(1)
    return ''


def extract_file_paths(text: str) -> List[str]:
    """
    Extract file paths from text.

    Args:
        text: Text to search

    Returns:
        List of potential file paths
    """
    pattern = r'\b[\w\-./\\]+\.(py|js|ts|java|cpp|c|h|go|rs|txt|md|json|yaml|yml)\b'
    matches = re.findall(pattern, text)
    return matches


def extract_keywords(text: str, min_length: int = 3) -> List[str]:
    """
    Extract keywords from text.

    Args:
        text: Text to analyze
        min_length: Minimum keyword length

    Returns:
        List of keywords
    """
    words = re.findall(
        r'\b[a-zA-Z]{' + str(min_length) + r',}\b', text.lower())

    stop_words = {
        'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all',
        'can', 'her', 'was', 'one', 'our', 'out', 'use', 'this',
        'that', 'with', 'from', 'have', 'has', 'had', 'what'
    }

    keywords = [w for w in words if w not in stop_words]
    return list(set(keywords))
