"""
Verification script to test basic imports and structure.
Run this after installing dependencies to verify setup.
"""

from config import DATA_DIR, EMBEDDINGS_DIR, CACHE_DIR, LOGS_DIR
import sys
from pathlib import Path

print("=" * 60)
print("AI CLI Assistant - Verification Script")
print("=" * 60)
print()

print("✓ Test 1: Python Version")
print(f"  Python {sys.version}")
assert sys.version_info >= (3, 8), "Python 3.8+ required"
print()

print("✓ Test 2: Core Imports")
try:
    import config
    print("  ✓ config")
    import cli
    print("  ✓ cli")
    import agents
    print("  ✓ agents")
    import tools
    print("  ✓ tools")
    import context
    print("  ✓ context")
    import memory
    print("  ✓ memory")
    import utils
    print("  ✓ utils")
    print("  All core modules imported successfully!")
except ImportError as e:
    print(f"  ✗ Import error: {e}")
    sys.exit(1)
print()

print("✓ Test 3: Data Directories")

for dir_name, dir_path in [
    ("data", DATA_DIR),
    ("embeddings", EMBEDDINGS_DIR),
    ("cache", CACHE_DIR),
    ("logs", LOGS_DIR)
]:
    if dir_path.exists():
        print(f"  ✓ {dir_name}: {dir_path}")
    else:
        print(f"  ✗ {dir_name}: {dir_path} (missing)")
print()

print("✓ Test 4: Optional Dependencies (might not be installed yet)")
optional_deps = [
    "langchain",
    "langchain_community",
    "rich",
    "ollama",
    "faiss"
]

for dep in optional_deps:
    try:
        __import__(dep)
        print(f"  ✓ {dep}")
    except ImportError:
        print(f"  ⚠ {dep} (not installed - run: pip install -r requirements.txt)")
print()

print("✓ Test 5: File Structure")
expected_files = [
    "main.py",
    "cli.py",
    "config.py",
    "requirements.txt",
    "agents/__init__.py",
    "agents/core_agent.py",
    "agents/command_agent.py",
    "agents/edit_agent.py",
    "tools/__init__.py",
    "tools/code_tools.py",
    "tools/file_tools.py",
    "tools/terminal_tools.py",
    "tools/git_tools.py",
    "context/__init__.py",
    "context/mcp_client.py",
    "context/context_manager.py",
    "context/vectorstore.py",
    "memory/__init__.py",
    "memory/memory_store.py",
    "utils/__init__.py",
    "utils/logger.py",
    "utils/formatter.py",
    "utils/parser.py",
]

missing_files = []
for file_path in expected_files:
    if Path(file_path).exists():
        print(f"  ✓ {file_path}")
    else:
        print(f"  ✗ {file_path} (missing)")
        missing_files.append(file_path)

if missing_files:
    print(f"\n  ⚠ Warning: {len(missing_files)} files missing")
else:
    print(f"\n  All {len(expected_files)} files present!")
print()

print("=" * 60)
print("Summary:")
print("=" * 60)

if missing_files:
    print("⚠ Setup incomplete - some files are missing")
    print("  Missing files:", ", ".join(missing_files))
else:
    print("✅ Project structure is complete!")
    print()
    print("Next steps:")
    print("  1. Install dependencies: pip install -r requirements.txt")
    print("  2. Install Ollama: https://ollama.ai")
    print("  3. Pull models: ollama pull llama3")
    print("  4. Run assistant: python main.py")

print("=" * 60)
