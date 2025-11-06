"""Code review and quality analysis tools."""
import subprocess
import re
from pathlib import Path
from typing import Dict, List, Any
from utils.logger import setup_logger

logger = setup_logger(__name__)


def review_last_commit() -> str:
    """Review the last git commit."""
    try:
        # Get last commit diff
        diff_result = subprocess.run(
            ['git', 'diff', 'HEAD~1', 'HEAD'],
            capture_output=True, text=True
        )
        
        # Get commit message
        msg_result = subprocess.run(
            ['git', 'log', '-1', '--pretty=%B'],
            capture_output=True, text=True
        )
        
        # Get changed files
        files_result = subprocess.run(
            ['git', 'diff', '--name-only', 'HEAD~1', 'HEAD'],
            capture_output=True, text=True
        )
        
        changed_files = files_result.stdout.strip().split('\n')
        
        review = f"""📝 **Commit Review**

**Commit Message:** {msg_result.stdout.strip()}

**Files Changed:** {len(changed_files)}
{chr(10).join(f'  - {f}' for f in changed_files[:10])}

**Diff Stats:**
{subprocess.run(['git', 'diff', '--stat', 'HEAD~1', 'HEAD'], capture_output=True, text=True).stdout}

**Review Suggestions:**
- ✓ Check if commit message follows conventional commits
- ✓ Ensure all changes are related to one logical change
- ✓ Look for any debug code or console.logs
- ✓ Verify tests are updated
"""
        
        return review
        
    except Exception as e:
        return f"Error reviewing commit: {str(e)}"


def check_security_vulnerabilities(file_path: str) -> str:
    """Check for common security vulnerabilities."""
    vulnerabilities = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
        
        # Check for common security issues
        patterns = {
            'eval': r'\beval\(',
            'exec': r'\bexec\(',
            'hardcoded_password': r'(password|pwd|pass)\s*=\s*["\'][^"\']+["\']',
            'sql_injection': r'(execute|cursor\.execute).*\+.*',
            'command_injection': r'(os\.system|subprocess\.call).*\+.*',
            'pickle': r'import\s+pickle|pickle\.loads',
        }
        
        for i, line in enumerate(lines, 1):
            for vuln_type, pattern in patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    vulnerabilities.append(f"Line {i}: Potential {vuln_type.replace('_', ' ')}: {line.strip()}")
        
        if vulnerabilities:
            return "🔒 **Security Issues Found:**\n\n" + "\n".join(vulnerabilities)
        else:
            return "✅ No obvious security vulnerabilities found!"
            
    except Exception as e:
        return f"Error: {str(e)}"


def suggest_performance_optimizations(file_path: str) -> str:
    """Suggest performance improvements."""
    suggestions = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
        
        # Check for performance anti-patterns
        for i, line in enumerate(lines, 1):
            # Nested loops
            if re.search(r'^\s+for\s+.*:\s*$', line):
                next_lines = '\n'.join(lines[i:i+5])
                if 'for ' in next_lines:
                    suggestions.append(f"Line {i}: Nested loop detected - consider list comprehension or optimization")
            
            # Multiple string concatenations
            if line.count('+') > 3 and ('"' in line or "'" in line):
                suggestions.append(f"Line {i}: Multiple string concatenations - use f-strings or join()")
            
            # List comprehension vs loop
            if re.search(r'for\s+\w+\s+in\s+.*:.*\.append\(', '\n'.join(lines[i:i+2])):
                suggestions.append(f"Line {i}: Consider using list comprehension instead of append in loop")
        
        if suggestions:
            return "⚡ **Performance Suggestions:**\n\n" + "\n".join(suggestions[:10])
        else:
            return "✅ No obvious performance issues found!"
            
    except Exception as e:
        return f"Error: {str(e)}"


def analyze_code_quality(file_path: str) -> str:
    """Comprehensive code quality analysis."""
    try:
        security = check_security_vulnerabilities(file_path)
        performance = suggest_performance_optimizations(file_path)
        
        # Calculate complexity (simple metric)
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        total_lines = len(lines)
        code_lines = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        comment_lines = len([l for l in lines if l.strip().startswith('#')])
        
        quality_report = f"""📊 **Code Quality Analysis for {Path(file_path).name}**

**Metrics:**
- Total lines: {total_lines}
- Code lines: {code_lines}
- Comment lines: {comment_lines}
- Comment ratio: {comment_lines/total_lines*100:.1f}%

{security}

{performance}
"""
        return quality_report
        
    except Exception as e:
        return f"Error: {str(e)}"


def get_review_tools() -> List[Dict[str, Any]]:
    """Get list of code review tools."""
    return [
        {
            'name': 'review_commit',
            'func': lambda x: review_last_commit(),
            'description': 'Review the last git commit'
        },
        {
            'name': 'check_security',
            'func': check_security_vulnerabilities,
            'description': 'Check for security vulnerabilities'
        },
        {
            'name': 'suggest_performance',
            'func': suggest_performance_optimizations,
            'description': 'Suggest performance optimizations'
        },
        {
            'name': 'analyze_quality',
            'func': analyze_code_quality,
            'description': 'Comprehensive code quality analysis'
        }
    ]
