"""Context manager for gathering relevant project context."""
from typing import List, Dict, Any, Optional
from pathlib import Path

from .mcp_client import MCPClient
from .vectorstore import VectorStoreManager
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ContextManager:
    """Manages project context for LLM interactions."""

    def __init__(self):
        """Initialize context manager."""
        self.mcp_client = MCPClient()
        self.vectorstore = VectorStoreManager()

    def get_context(self, query: str, max_items: int = 5) -> str:
        """
        Get relevant context for a query.

        Args:
            query: User query or task
            max_items: Maximum context items to return

        Returns:
            Formatted context string
        """
        context_parts = []

        if self.mcp_client.is_available():
            mcp_results = self.mcp_client.search_code(query, limit=max_items)
            if mcp_results:
                context_parts.append(self._format_mcp_results(mcp_results))

        else:
            vector_results = self.vectorstore.search(query, k=max_items)
            if vector_results:
                context_parts.append(
                    self._format_vector_results(vector_results))

        if not context_parts:
            return ""

        return "\n\n".join(context_parts)

    def get_file_context(self, file_path: str) -> Optional[str]:
        """
        Get context for a specific file.

        Args:
            file_path: Path to file

        Returns:
            File context
        """
        if self.mcp_client.is_available():
            mcp_context = self.mcp_client.get_file_context(file_path)
            if mcp_context:
                return self._format_file_context(mcp_context)

        try:
            path = Path(file_path)
            if not path.exists():
                return None

            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            return f"File: {file_path}\nLines: {len(content.splitlines())}\n"

        except Exception as e:
            logger.error(f"Error getting file context: {e}")
            return None

    def index_project(self, project_path: str) -> bool:
        """
        Index a project for better context retrieval.

        Args:
            project_path: Path to project

        Returns:
            Success status
        """
        if self.mcp_client.is_available():
            result = self.mcp_client.index_repository(project_path)
            if result['success']:
                logger.info(f"Indexed project via MCP: {project_path}")
                return True

        try:
            self.vectorstore.index_directory(project_path)
            logger.info(f"Indexed project via vectorstore: {project_path}")
            return True
        except Exception as e:
            logger.error(f"Error indexing project: {e}")
            return False

    def _format_mcp_results(self, results: List[Dict[str, Any]]) -> str:
        """Format MCP search results."""
        formatted = "Relevant code from MCP:\n\n"
        for i, result in enumerate(results, 1):
            formatted += f"{i}. {result.get('file', 'Unknown')}:\n"
            formatted += f"   {result.get('snippet', '')}\n\n"
        return formatted

    def _format_vector_results(self, results: List[tuple]) -> str:
        """Format vectorstore search results."""
        formatted = "Relevant code:\n\n"
        for i, (doc, score) in enumerate(results, 1):
            formatted += f"{i}. Score: {score:.2f}\n"
            formatted += f"   {doc.page_content[:200]}...\n\n"
        return formatted

    def _format_file_context(self, context: Dict[str, Any]) -> str:
        """Format file context from MCP."""
        formatted = f"File: {context.get('path', 'Unknown')}\n"

        if 'imports' in context:
            formatted += f"Imports: {', '.join(context['imports'])}\n"

        if 'functions' in context:
            formatted += f"Functions: {', '.join(context['functions'])}\n"

        if 'classes' in context:
            formatted += f"Classes: {', '.join(context['classes'])}\n"

        return formatted
