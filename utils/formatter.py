"""Formatting utilities for output display."""
from typing import Any
import json
from pygments import highlight
from pygments.lexers import get_lexer_by_name, PythonLexer
from pygments.formatters import TerminalFormatter


def format_code(code: str, language: str = "python") -> str:
    """
    Format code with syntax highlighting.

    Args:
        code: Code to format
        language: Programming language

    Returns:
        Formatted code string
    """
    try:
        lexer = get_lexer_by_name(language)
        formatted = highlight(code, lexer, TerminalFormatter())
        return formatted
    except Exception:
        return code


def format_output(data: Any, indent: int = 2) -> str:
    """
    Format data for display.

    Args:
        data: Data to format
        indent: Indentation level

    Returns:
        Formatted string
    """
    if isinstance(data, (dict, list)):
        return json.dumps(data, indent=indent)
    else:
        return str(data)


def format_table(headers: list, rows: list) -> str:
    """
    Format data as a simple table.

    Args:
        headers: Table headers
        rows: Table rows

    Returns:
        Formatted table string
    """
    if not rows:
        return "No data"

    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    header_row = "|" + \
        "|".join(f" {str(h):{w}} " for h, w in zip(headers, col_widths)) + "|"

    data_rows = []
    for row in rows:
        data_row = "|" + \
            "|".join(f" {str(c):{w}} " for c, w in zip(row, col_widths)) + "|"
        data_rows.append(data_row)

    table = "\n".join([separator, header_row, separator] +
                      data_rows + [separator])
    return table


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
