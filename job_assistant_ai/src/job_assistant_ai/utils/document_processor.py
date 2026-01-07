"""
Document processing utilities for extracting text from various file formats.

This module handles PDF, DOCX, and TXT file processing with robust error handling,
text cleaning, and extraction optimizations for resume content.
"""

import re
import logging
from pathlib import Path
from typing import Optional

# PDF processing
try:
    from pypdf import PdfReader
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# DOCX processing
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


# Configure logging
logger = logging.getLogger(__name__)


class DocumentProcessingError(Exception):
    """Exception raised when document processing fails."""
    pass


def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text from documents.
    
    Removes excessive whitespace, special characters, and formatting artifacts
    while preserving document structure and readability.
    
    Args:
        text: Raw extracted text
    
    Returns:
        Cleaned and normalized text
        
    Example:
        >>> clean_text("Name:    John   Doe\\n\\n\\n\\nEmail: john@example.com")
        "Name: John Doe\\n\\nEmail: john@example.com"
    """
    if not text:
        return ""
    
    # Remove null bytes and control characters (except newlines and tabs)
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    
    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple newlines with maximum 2 newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove spaces at start/end of lines
    text = '\n'.join(line.strip() for line in text.split('\n'))
    
    # Remove empty lines at start and end
    text = text.strip()
    
    return text


def extract_text_from_txt(file_path: str) -> str:
    """
    Extract text from a plain text file with encoding detection.
    
    Args:
        file_path: Path to the text file
    
    Returns:
        Extracted text content
        
    Raises:
        DocumentProcessingError: If file cannot be read
        FileNotFoundError: If file doesn't exist
    """
    try:
        # Try UTF-8 first (most common)
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
    except UnicodeDecodeError:
        # Fallback to latin-1 if UTF-8 fails
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                text = f.read()
            logger.warning(f"Used latin-1 encoding for {file_path}")
        except Exception as e:
            raise DocumentProcessingError(
                f"Failed to read text file with any encoding: {e}"
            )
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise DocumentProcessingError(f"Error reading text file: {e}")
    
    return clean_text(text)


def extract_text_from_pdf(file_path: str, use_fallback: bool = True) -> str:
    """
    Extract text from a PDF file with multiple extraction strategies.
    
    First attempts extraction with pdfplumber (better layout preservation),
    then falls back to pypdf if needed.
    
    Args:
        file_path: Path to the PDF file
        use_fallback: Whether to try fallback method if primary fails
    
    Returns:
        Extracted text content
        
    Raises:
        DocumentProcessingError: If extraction fails
        ImportError: If PDF libraries not installed
    """
    if not PDF_AVAILABLE:
        raise ImportError(
            "PDF processing libraries not installed. "
            "Install with: pip install pypdf pdfplumber"
        )
    
    text = ""
    
    # Primary method: pdfplumber (better for resumes with formatting)
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {e}")
                    continue
        
        if text.strip():
            logger.info(f"Successfully extracted text from PDF using pdfplumber")
            return clean_text(text)
    
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {e}")
    
    # Fallback method: pypdf
    if use_fallback:
        try:
            reader = PdfReader(file_path)
            for page_num, page in enumerate(reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {e}")
                    continue
            
            if text.strip():
                logger.info(f"Successfully extracted text from PDF using pypdf")
                return clean_text(text)
        
        except Exception as e:
            logger.error(f"pypdf extraction failed: {e}")
    
    # If we get here, both methods failed
    if not text.strip():
        raise DocumentProcessingError(
            "Failed to extract text from PDF. "
            "The file may be corrupted, encrypted, or contain only images. "
            "Please try a different file or convert it to DOCX/TXT format."
        )
    
    return clean_text(text)


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from a DOCX (Word) file.
    
    Extracts text from paragraphs and tables while preserving basic structure.
    
    Args:
        file_path: Path to the DOCX file
    
    Returns:
        Extracted text content
        
    Raises:
        DocumentProcessingError: If extraction fails
        ImportError: If python-docx not installed
    """
    if not DOCX_AVAILABLE:
        raise ImportError(
            "DOCX processing library not installed. "
            "Install with: pip install python-docx"
        )
    
    try:
        doc = Document(file_path)
        text_parts = []
        
        # Extract text from paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    text_parts.append(' | '.join(row_text))
        
        text = '\n\n'.join(text_parts)
        
        if not text.strip():
            raise DocumentProcessingError(
                "DOCX file appears to be empty or contains no extractable text."
            )
        
        logger.info(f"Successfully extracted text from DOCX")
        return clean_text(text)
    
    except Exception as e:
        if isinstance(e, DocumentProcessingError):
            raise
        raise DocumentProcessingError(f"Error reading DOCX file: {e}")


def extract_text(file_path: str) -> str:
    """
    Auto-detect file type and extract text using appropriate method.
    
    Supports PDF, DOCX, DOC (as DOCX), and TXT files.
    
    Args:
        file_path: Path to the file
    
    Returns:
        Extracted and cleaned text
        
    Raises:
        DocumentProcessingError: If extraction fails
        ValueError: If file type is not supported
        
    Example:
        >>> text = extract_text("resume.pdf")
        >>> print(text[:100])
        "John Doe\\nSoftware Engineer\\nEmail: john@example.com..."
    """
    file_ext = Path(file_path).suffix.lower()
    
    extractors = {
        '.pdf': extract_text_from_pdf,
        '.docx': extract_text_from_docx,
        '.doc': extract_text_from_docx,  # Try treating .doc as .docx
        '.txt': extract_text_from_txt,
    }
    
    extractor = extractors.get(file_ext)
    
    if not extractor:
        raise ValueError(
            f"Unsupported file type: {file_ext}. "
            f"Supported types: {', '.join(extractors.keys())}"
        )
    
    try:
        return extractor(file_path)
    except Exception as e:
        raise DocumentProcessingError(
            f"Failed to extract text from {file_ext} file: {e}"
        )


def get_text_stats(text: str) -> dict:
    """
    Calculate statistics about extracted text.
    
    Useful for logging, debugging, and validation.
    
    Args:
        text: Text content
    
    Returns:
        Dictionary with text statistics
        
    Example:
        >>> stats = get_text_stats("Hello world! This is a test.")
        >>> stats
        {'char_count': 29, 'word_count': 6, 'line_count': 1}
    """
    return {
        'char_count': len(text),
        'word_count': len(text.split()),
        'line_count': len(text.split('\n')),
        'non_whitespace_char_count': len(text.replace(' ', '').replace('\n', ''))
    }
