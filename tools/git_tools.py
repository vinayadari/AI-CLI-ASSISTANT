"""Tools for Git operations."""
from typing import List, Dict, Any
from pathlib import Path
import subprocess

from utils.logger import setup_logger

logger = setup_logger(__name__)


def git_command(command: str, cwd: str = ".") -> Dict[str, Any]:
    """
    Execute a git command.

    Args:
        command: Git command to execute
        cwd: Working directory

    Returns:
        Command result
    """
    try:
        result = subprocess.run(
            f"git {command}",
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )

        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr
        }
    except Exception as e:
        logger.error(f"Git command error: {e}")
        return {
            'success': False,
            'output': '',
            'error': str(e)
        }


def git_status(directory: str = ".") -> str:
    """
    Get git status.

    Args:
        directory: Repository directory

    Returns:
        Git status output
    """
    result = git_command("status", directory)

    if result['success']:
        return result['output']
    else:
        return f"Error: {result['error']}"


def git_diff(file_path: str = "", directory: str = ".") -> str:
    """
    Get git diff.

    Args:
        file_path: Specific file to diff (optional)
        directory: Repository directory

    Returns:
        Git diff output
    """
    command = f"diff {file_path}".strip()
    result = git_command(command, directory)

    if result['success']:
        return result['output'] if result['output'] else "No changes"
    else:
        return f"Error: {result['error']}"


def git_log(count: int = 10, directory: str = ".") -> str:
    """
    Get git log.

    Args:
        count: Number of commits to show
        directory: Repository directory

    Returns:
        Git log output
    """
    result = git_command(f"log --oneline -n {count}", directory)

    if result['success']:
        return result['output']
    else:
        return f"Error: {result['error']}"


def git_commit(message: str, directory: str = ".") -> str:
    """
    Create a git commit.

    Args:
        message: Commit message
        directory: Repository directory

    Returns:
        Commit result
    """
    add_result = git_command("add .", directory)
    if not add_result['success']:
        return f"Error staging files: {add_result['error']}"

    result = git_command(f'commit -m "{message}"', directory)

    if result['success']:
        return f"Committed successfully: {message}"
    else:
        return f"Error committing: {result['error']}"


def git_branch(directory: str = ".") -> str:
    """
    List git branches.

    Args:
        directory: Repository directory

    Returns:
        List of branches
    """
    result = git_command("branch -a", directory)

    if result['success']:
        return result['output']
    else:
        return f"Error: {result['error']}"


def git_checkout(branch: str, directory: str = ".") -> str:
    """
    Checkout a git branch.

    Args:
        branch: Branch name
        directory: Repository directory

    Returns:
        Checkout result
    """
    result = git_command(f"checkout {branch}", directory)

    if result['success']:
        return f"Switched to branch: {branch}"
    else:
        return f"Error: {result['error']}"


def get_git_tools() -> List[Dict[str, Any]]:
    """Get list of git operation tools."""
    return [
        {
            'name': 'git_status',
            'func': git_status,
            'description': 'Get git repository status. Input should be repository directory (optional).'
        },
        {
            'name': 'git_diff',
            'func': lambda x: git_diff(
                *x.split(',')) if ',' in x else git_diff(x) if x else git_diff(),
            'description': 'Get git diff. Input can be empty, file_path, or file_path,directory.'
        },
        {
            'name': 'git_log',
            'func': lambda x: git_log(int(x)) if x.isdigit() else git_log(),
            'description': 'Get git log. Input should be number of commits to show (optional).'
        },
        {
            'name': 'git_commit',
            'func': lambda x: git_commit(
                *x.split('|')) if '|' in x else git_commit(x),
            'description': 'Create a git commit. Input should be message or message|directory.'
        },
        {
            'name': 'git_branch',
            'func': git_branch,
            'description': 'List git branches. Input should be repository directory (optional).'
        },
        {
            'name': 'git_checkout',
            'func': lambda x: git_checkout(*x.split(',')),
            'description': 'Checkout a branch. Input should be branch_name or branch_name,directory.'
        }
    ]
