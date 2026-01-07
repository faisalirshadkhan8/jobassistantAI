"""
Resume parsing tool for CrewAI agents.

This tool provides a unified interface for resume text extraction,
combining file validation and document processing with intelligent error handling.
"""

import logging
from typing import Type
from pathlib import Path

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

from ..utils.validators import (
    validate_file_type,
    validate_file_size,
    validate_file_exists,
    validate_resume_content,
    ValidationError
)
from ..utils.document_processor import (
    extract_text,
    get_text_stats,
    DocumentProcessingError
)


logger = logging.getLogger(__name__)


class ResumeParserInput(BaseModel):
    """Input schema for ResumeParserTool."""
    file_path: str = Field(
        ...,
        description="Absolute path to the resume file (PDF, DOCX, or TXT format)"
    )


class ResumeParserTool(BaseTool):
    """
    Tool for parsing resume files and extracting text content.
    
    This tool handles:
    - File validation (type, size, existence)
    - Text extraction from PDF, DOCX, and TXT files
    - Content validation (ensures it looks like a resume)
    - Error handling with detailed feedback
    
    Usage:
        tool = ResumeParserTool()
        result = tool._run(file_path="/path/to/resume.pdf")
    """
    
    name: str = "Resume Parser"
    description: str = (
        "Extracts text content from resume files (PDF, DOCX, TXT). "
        "Validates file format and content to ensure it's a valid resume. "
        "Returns cleaned, readable text ready for analysis. "
        "Use this tool when you need to read and process uploaded resume files."
    )
    args_schema: Type[BaseModel] = ResumeParserInput
    
    def __init__(self, **kwargs):
        """Initialize the resume parser tool."""
        super().__init__(**kwargs)
        logger.info("ResumeParserTool initialized")
    
    def _run(self, file_path: str) -> str:
        """
        Parse a resume file and extract text content.
        
        Args:
            file_path: Path to the resume file
        
        Returns:
            Extracted and cleaned resume text
            
        Raises:
            Various exceptions with detailed error messages
        """
        try:
            logger.info(f"Parsing resume from: {file_path}")
            
            # Step 1: Validate file exists
            try:
                validate_file_exists(file_path)
            except (FileNotFoundError, PermissionError) as e:
                error_msg = f"File access error: {e}"
                logger.error(error_msg)
                return f"ERROR: {error_msg}"
            
            # Step 2: Validate file type
            try:
                validate_file_type(file_path, allowed_extensions=['pdf', 'docx', 'doc', 'txt'])
            except ValidationError as e:
                error_msg = f"Invalid file type: {e}"
                logger.error(error_msg)
                return f"ERROR: {error_msg}"
            
            # Step 3: Validate file size (10 MB limit)
            try:
                validate_file_size(file_path, max_size_mb=10.0)
            except ValidationError as e:
                error_msg = f"File too large: {e}"
                logger.error(error_msg)
                return f"ERROR: {error_msg}"
            
            # Step 4: Extract text
            try:
                text = extract_text(file_path)
            except (DocumentProcessingError, ValueError, ImportError) as e:
                error_msg = f"Text extraction failed: {e}"
                logger.error(error_msg)
                return f"ERROR: {error_msg}"
            
            # Step 5: Validate content looks like a resume
            try:
                validate_resume_content(text)
            except ValidationError as e:
                error_msg = f"Content validation failed: {e}"
                logger.error(error_msg)
                return f"ERROR: {error_msg}"
            
            # Step 6: Log stats and return
            stats = get_text_stats(text)
            logger.info(
                f"Successfully parsed resume: "
                f"{stats['char_count']} chars, "
                f"{stats['word_count']} words, "
                f"{stats['line_count']} lines"
            )
            
            return text
        
        except Exception as e:
            # Catch-all for unexpected errors
            error_msg = f"Unexpected error during resume parsing: {type(e).__name__}: {e}"
            logger.exception(error_msg)
            return f"ERROR: {error_msg}"


# Convenience function for direct usage (non-CrewAI contexts)
def parse_resume_file(file_path: str) -> str:
    """
    Parse a resume file and extract text (standalone function).
    
    This is a convenience function that can be used outside of CrewAI contexts,
    such as in API routes or CLI scripts.
    
    Args:
        file_path: Path to the resume file
    
    Returns:
        Extracted resume text
        
    Raises:
        ValidationError: If file validation fails
        DocumentProcessingError: If text extraction fails
        
    Example:
        >>> text = parse_resume_file("uploads/john_doe_resume.pdf")
        >>> print(text[:100])
        "John Doe\\nSoftware Engineer\\n..."
    """
    tool = ResumeParserTool()
    result = tool._run(file_path=file_path)
    
    # Check if result contains error
    if result.startswith("ERROR:"):
        raise DocumentProcessingError(result.replace("ERROR: ", ""))
    
    return result
