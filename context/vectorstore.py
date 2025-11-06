"""Vector store management for semantic code search."""
from typing import List, Tuple, Optional
from pathlib import Path


from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from config import (
    VECTORSTORE_TYPE, EMBEDDING_MODEL, CHUNK_SIZE,
    CHUNK_OVERLAP, EMBEDDINGS_DIR, OLLAMA_BASE_URL
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


class VectorStoreManager:
    """Manages vector store for semantic code search."""

    def __init__(self):
        """Initialize vector store manager."""
        self.embeddings = OllamaEmbeddings(
            model=EMBEDDING_MODEL,
            base_url=OLLAMA_BASE_URL
        )
        self.vectorstore = None
        self.store_path = EMBEDDINGS_DIR / "faiss_index"

        self._load_store()

    def _load_store(self):
        """Load existing vector store if available."""
        try:
            if self.store_path.exists():
                self.vectorstore = FAISS.load_local(
                    str(self.store_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logger.info("Loaded existing vector store")
        except Exception as e:
            logger.warning(f"Could not load vector store: {e}")
            self.vectorstore = None

    def _save_store(self):
        """Save vector store to disk."""
        try:
            if self.vectorstore:
                self.vectorstore.save_local(str(self.store_path))
                logger.info("Saved vector store")
        except Exception as e:
            logger.error(f"Error saving vector store: {e}")

    def index_directory(self, directory: str, file_patterns: Optional[List[str]] = None):
        """
        Index all code files in a directory.

        Args:
            directory: Directory to index
            file_patterns: List of file patterns to include (e.g., ['*.py', '*.js'])
        """
        if file_patterns is None:
            file_patterns = ['*.py', '*.js', '*.ts',
                             '*.java', '*.cpp', '*.c', '*.go']

        documents = []
        path = Path(directory)

        for pattern in file_patterns:
            for file_path in path.rglob(pattern):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                    doc = Document(
                        page_content=content,
                        metadata={
                            'source': str(file_path),
                            'filename': file_path.name,
                            'extension': file_path.suffix
                        }
                    )
                    documents.append(doc)

                except Exception as e:
                    logger.warning(f"Could not read {file_path}: {e}")

        if not documents:
            logger.warning(f"No documents found in {directory}")
            return

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len
        )
        split_docs = text_splitter.split_documents(documents)

        try:
            if self.vectorstore is None:
                self.vectorstore = FAISS.from_documents(
                    split_docs, self.embeddings)
            else:
                self.vectorstore.add_documents(split_docs)

            self._save_store()
            logger.info(
                f"Indexed {len(documents)} files ({len(split_docs)} chunks)")

        except Exception:
            pass

    def search(self, query: str, k: int = 5) -> List[Tuple[Document, float]]:
        """
        Search for relevant code.

        Args:
            query: Search query
            k: Number of results

        Returns:
            List of (document, score) tuples
        """
        if self.vectorstore is None:
            logger.warning("Vector store not initialized")
            return []

        try:
            results = self.vectorstore.similarity_search_with_score(query, k=k)
            return results
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return []

    def clear(self):
        """Clear the vector store."""
        self.vectorstore = None
        if self.store_path.exists():
            import shutil
            shutil.rmtree(self.store_path)
        logger.info("Vector store cleared")
