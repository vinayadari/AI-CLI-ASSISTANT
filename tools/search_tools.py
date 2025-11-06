"""Smart search and navigation tools."""
import ast
import re
from pathlib import Path
from typing import List, Dict, Any
from utils.logger import setup_logger

logger = setup_logger(__name__)


def find_function_usage(function_name: str, directory: str = '.') -> str:
    """Find all usages of a function."""
    usages = []
    
    for file_path in Path(directory).rglob('*.py'):
        if any(x in str(file_path) for x in ['venv', 'node_modules', '__pycache__']):
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            if function_name in content:
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name) and node.func.id == function_name:
                            usages.append(f"{file_path}:Line {node.lineno}")
        except:
            pass
    
    return f"Found {len(usages)} usages of '{function_name}':\n" + "\n".join(usages[:20]) if usages else f"No usages of '{function_name}' found"


def find_by_keyword(keyword: str, directory: str = '.') -> str:
    """Semantic search for code containing keyword."""
    results = []
    
    for file_path in Path(directory).rglob('*.py'):
        if any(x in str(file_path) for x in ['venv', 'node_modules', '__pycache__']):
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for i, line in enumerate(f, 1):
                    if keyword.lower() in line.lower():
                        results.append(f"{file_path}:{i} - {line.strip()}")
        except:
            pass
    
    return "\n".join(results[:30]) if results else f"No matches for '{keyword}'"


def find_all_api_endpoints(directory: str = '.') -> str:
    """Find all API endpoint definitions."""
    endpoints = []
    
    # Common patterns for API routes
    patterns = [
        r'@app\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',  # Flask/FastAPI
        r'@router\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',
        r'Route::(get|post|put|delete|patch)\(["\']([^"\']+)["\']',  # Laravel
        r'app\.(get|post|put|delete|patch)\(["\']([^"\']+)["\']',  # Express
    ]
    
    for file_path in Path(directory).rglob('*'):
        if file_path.suffix not in ['.py', '.js', '.ts', '.php']:
            continue
        if any(x in str(file_path) for x in ['venv', 'node_modules', '__pycache__']):
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
            for pattern in patterns:
                for match in re.finditer(pattern, content):
                    method = match.group(1).upper()
                    path = match.group(2)
                    endpoints.append(f"{method:6} {path:40} ({file_path})")
        except:
            pass
    
    return "🌐 **API Endpoints:**\n\n" + "\n".join(sorted(set(endpoints))) if endpoints else "No API endpoints found"


def find_class_definitions(class_name: str, directory: str = '.') -> str:
    """Find where a class is defined."""
    results = []
    
    for file_path in Path(directory).rglob('*.py'):
        if any(x in str(file_path) for x in ['venv', 'node_modules', '__pycache__']):
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and class_name.lower() in node.name.lower():
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    results.append(f"{file_path}:Line {node.lineno}\n  Class: {node.name}\n  Methods: {', '.join(methods[:10])}")
        except:
            pass
    
    return "\n\n".join(results) if results else f"Class '{class_name}' not found"


def generate_dependency_graph(file_path: str) -> str:
    """Generate import dependency graph for a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        imports = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
        
        return f"📦 **Dependencies for {Path(file_path).name}:**\n\n" + "\n".join(f"  - {imp}" for imp in sorted(set(imports)))
        
    except Exception as e:
        return f"Error: {str(e)}"


def get_search_tools() -> List[Dict[str, Any]]:
    """Get list of search/navigation tools."""
    return [
        {
            'name': 'find_function',
            'func': lambda x: find_function_usage(*x.split('|')) if '|' in x else find_function_usage(x),
            'description': 'Find all usages of a function. Input: function_name or function_name|directory'
        },
        {
            'name': 'find_keyword',
            'func': lambda x: find_by_keyword(*x.split('|')) if '|' in x else find_by_keyword(x),
            'description': 'Search for keyword in codebase. Input: keyword or keyword|directory'
        },
        {
            'name': 'find_api_endpoints',
            'func': lambda x: find_all_api_endpoints(x if x else '.'),
            'description': 'Find all API endpoints in project'
        },
        {
            'name': 'find_class',
            'func': lambda x: find_class_definitions(*x.split('|')) if '|' in x else find_class_definitions(x),
            'description': 'Find class definitions. Input: class_name or class_name|directory'
        },
        {
            'name': 'dependency_graph',
            'func': generate_dependency_graph,
            'description': 'Show import dependencies for a file'
        }
    ]
