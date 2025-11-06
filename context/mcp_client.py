"""MCP (Model Context Protocol) client for context synchronization."""
import requests
from typing import Dict, List, Any, Optional
from pathlib import Path

from config import MCP_ENABLED, MCP_SERVER_URL
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MCPClient:
    """Client for interacting with MCP server."""

    def __init__(self, server_url: str = MCP_SERVER_URL):
        """
        Initialize MCP client.

        Args:
            server_url: URL of MCP server
        """
        self.server_url = server_url
        self.enabled = MCP_ENABLED

    def is_available(self) -> bool:
        """Check if MCP server is available."""
        if not self.enabled:
            return False

        try:
            response = requests.get(f"{self.server_url}/health", timeout=2)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"MCP server not available: {e}")
            return False

    def index_repository(self, repo_path: str) -> Dict[str, Any]:
        """
        Index a code repository.

        Args:
            repo_path: Path to repository

        Returns:
            Indexing result
        """
        if not self.is_available():
            return {'success': False, 'error': 'MCP server not available'}

        try:
            response = requests.post(
                f"{self.server_url}/index",
                json={'repo_path': repo_path},
                timeout=30
            )

            if response.status_code == 200:
                return {'success': True, 'data': response.json()}
            else:
                return {'success': False, 'error': response.text}

        except Exception as e:
            logger.error(f"Error indexing repository: {e}")
            return {'success': False, 'error': str(e)}

    def get_file_context(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Get context for a specific file.

        Args:
            file_path: Path to file

        Returns:
            File context information
        """
        if not self.is_available():
            return None

        try:
            response = requests.get(
                f"{self.server_url}/context/file",
                params={'path': file_path},
                timeout=5
            )

            if response.status_code == 200:
                return response.json()
            else:
                return None

        except Exception as e:
            logger.error(f"Error getting file context: {e}")
            return None

    def search_code(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search code using MCP.

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of search results
        """
        if not self.is_available():
            return []

        try:
            response = requests.post(
                f"{self.server_url}/search",
                json={'query': query, 'limit': limit},
                timeout=10
            )

            if response.status_code == 200:
                return response.json().get('results', [])
            else:
                return []

        except Exception as e:
            logger.error(f"Error searching code: {e}")
            return []

    def get_dependencies(self, file_path: str) -> List[str]:
        """
        Get dependencies for a file.

        Args:
            file_path: Path to file

        Returns:
            List of dependency file paths
        """
        if not self.is_available():
            return []

        try:
            response = requests.get(
                f"{self.server_url}/dependencies",
                params={'path': file_path},
                timeout=5
            )

            if response.status_code == 200:
                return response.json().get('dependencies', [])
            else:
                return []

        except Exception as e:
            logger.error(f"Error getting dependencies: {e}")
            return []
