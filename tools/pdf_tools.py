"""Tools for PDF file operations."""
from pathlib import Path
from typing import List, Dict, Any

from utils.logger import setup_logger

logger = setup_logger(__name__)


def read_pdf(file_path: str) -> str:
    """
    Read and extract text from a PDF file.

    Args:
        file_path: Path to PDF file

    Returns:
        Extracted text from PDF
    """
    try:
        from PyPDF2 import PdfReader

        pdf_path = Path(file_path)
        if not pdf_path.exists():
            return f"Error: File not found - {file_path}"

        if not file_path.lower().endswith('.pdf'):
            return f"Error: File is not a PDF - {file_path}"

        reader = PdfReader(file_path)
        text_content = []

        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                text_content.append(f"--- Page {page_num} ---\n{text}")

        if not text_content:
            return f"PDF file appears to be empty or contains no extractable text: {file_path}"

        result = f"PDF: {file_path}\nTotal pages: {len(reader.pages)}\n\n"
        result += "\n\n".join(text_content)

        logger.info(
            f"Successfully read PDF: {file_path} ({len(reader.pages)} pages)")
        return result

    except ImportError:
        return "Error: PyPDF2 library not installed. Run: pip install pypdf2"
    except Exception as e:
        logger.error(f"Error reading PDF {file_path}: {e}")
        return f"Error reading PDF: {str(e)}"


def extract_pdf_metadata(file_path: str) -> str:
    """
    Extract metadata from a PDF file.

    Args:
        file_path: Path to PDF file

    Returns:
        PDF metadata as formatted string
    """
    try:
        from PyPDF2 import PdfReader

        pdf_path = Path(file_path)
        if not pdf_path.exists():
            return f"Error: File not found - {file_path}"

        reader = PdfReader(file_path)
        metadata = reader.metadata

        result = f"PDF Metadata: {file_path}\n\n"
        result += f"Pages: {len(reader.pages)}\n"

        if metadata:
            result += f"Title: {metadata.get('/Title', 'N/A')}\n"
            result += f"Author: {metadata.get('/Author', 'N/A')}\n"
            result += f"Subject: {metadata.get('/Subject', 'N/A')}\n"
            result += f"Creator: {metadata.get('/Creator', 'N/A')}\n"
            result += f"Producer: {metadata.get('/Producer', 'N/A')}\n"
            result += f"Creation Date: {metadata.get('/CreationDate', 'N/A')}\n"
        else:
            result += "No metadata available\n"

        logger.info(f"Extracted metadata from PDF: {file_path}")
        return result

    except ImportError:
        return "Error: PyPDF2 library not installed. Run: pip install pypdf2"
    except Exception as e:
        logger.error(f"Error extracting PDF metadata {file_path}: {e}")
        return f"Error: {str(e)}"


def search_pdf(file_path: str, search_term: str) -> str:
    """
    Search for text in a PDF file.

    Args:
        file_path: Path to PDF file
        search_term: Text to search for

    Returns:
        Search results with page numbers
    """
    try:
        from PyPDF2 import PdfReader

        pdf_path = Path(file_path)
        if not pdf_path.exists():
            return f"Error: File not found - {file_path}"

        reader = PdfReader(file_path)
        results = []

        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if search_term.lower() in text.lower():
                lines = text.split('\n')
                for line in lines:
                    if search_term.lower() in line.lower():
                        results.append(f"Page {page_num}: {line.strip()}")

        if not results:
            return f"No matches found for '{search_term}' in {file_path}"

        result = f"Search results for '{search_term}' in {file_path}:\n\n"
        result += "\n".join(results[:20])  # Limit to first 20 results

        if len(results) > 20:
            result += f"\n\n... and {len(results) - 20} more matches"

        logger.info(
            f"Found {len(results)} matches for '{search_term}' in {file_path}")
        return result

    except ImportError:
        return "Error: PyPDF2 library not installed. Run: pip install pypdf2"
    except Exception as e:
        logger.error(f"Error searching PDF {file_path}: {e}")
        return f"Error: {str(e)}"


def get_pdf_tools() -> List[Dict[str, Any]]:
    """Get list of PDF operation tools."""
    return [
        {
            'name': 'read_pdf',
            'func': read_pdf,
            'description': 'Read and extract text from a PDF file. Input should be a PDF file path.'
        },
        {
            'name': 'extract_pdf_metadata',
            'func': extract_pdf_metadata,
            'description': 'Extract metadata from a PDF file. Input should be a PDF file path.'
        },
        {
            'name': 'search_pdf',
            'func': lambda x: search_pdf(*x.split('|', 1)) if '|' in x else search_pdf(x, ''),
            'description': 'Search for text in a PDF. Input should be file_path|search_term.'
        }
    ]
