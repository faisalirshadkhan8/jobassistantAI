"""
File validation utilities for Job Assistant AI.

This module provides robust validation functions for uploaded files,
ensuring they meet size, type, and content requirements before processing.
"""

from typing import List, Optional
import os
from pathlib import Path


class ValidationError(Exception):
    """Custom exception for validation failures."""
    pass


def validate_file_type(
    file_path: str,
    allowed_extensions: Optional[List[str]] = None
) -> bool:
    """
    Validate that a file has an allowed extension.
    
    Args:
        file_path: Path to the file to validate
        allowed_extensions: List of allowed extensions (e.g., ['pdf', 'docx', 'txt'])
                          If None, defaults to ['pdf', 'docx', 'doc', 'txt']
    
    Returns:
        True if file type is valid
        
    Raises:
        ValidationError: If file type is not allowed
        
    Example:
        >>> validate_file_type("resume.pdf", ["pdf", "docx"])
        True
        >>> validate_file_type("resume.exe", ["pdf", "docx"])
        ValidationError: Invalid file type...
    """
    if allowed_extensions is None:
        allowed_extensions = ['pdf', 'docx', 'doc', 'txt']
    
    # Convert to lowercase for case-insensitive comparison
    allowed_extensions = [ext.lower() for ext in allowed_extensions]
    
    # Get file extension
    file_ext = Path(file_path).suffix.lstrip('.').lower()
    
    if not file_ext:
        raise ValidationError(
            "File has no extension. Please provide a valid file with extension "
            f"({', '.join(allowed_extensions)})"
        )
    
    if file_ext not in allowed_extensions:
        raise ValidationError(
            f"Invalid file type '.{file_ext}'. "
            f"Allowed types: {', '.join(allowed_extensions)}"
        )
    
    return True


def validate_file_size(
    file_path: str,
    max_size_mb: float = 10.0
) -> bool:
    """
    Validate that a file does not exceed maximum size limit.
    
    Args:
        file_path: Path to the file to validate
        max_size_mb: Maximum allowed file size in megabytes (default: 10 MB)
    
    Returns:
        True if file size is valid
        
    Raises:
        ValidationError: If file is too large or doesn't exist
        FileNotFoundError: If file doesn't exist
        
    Example:
        >>> validate_file_size("resume.pdf", max_size_mb=10.0)
        True
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    file_size_bytes = os.path.getsize(file_path)
    file_size_mb = file_size_bytes / (1024 * 1024)
    
    if file_size_mb > max_size_mb:
        raise ValidationError(
            f"File size ({file_size_mb:.2f} MB) exceeds maximum allowed size "
            f"({max_size_mb} MB). Please upload a smaller file."
        )
    
    return True


def validate_text_length(
    text: str,
    min_length: int = 100,
    max_length: Optional[int] = None,
    field_name: str = "Text"
) -> bool:
    """
    Validate that text content meets minimum/maximum length requirements.
    
    Args:
        text: Text content to validate
        min_length: Minimum required character count (default: 100)
        max_length: Maximum allowed character count (optional)
        field_name: Name of the field for error messages (default: "Text")
    
    Returns:
        True if text length is valid
        
    Raises:
        ValidationError: If text is too short or too long
        
    Example:
        >>> validate_text_length("Short", min_length=100)
        ValidationError: Text is too short...
        >>> validate_text_length("A" * 200, min_length=100)
        True
    """
    text_length = len(text.strip())
    
    if text_length < min_length:
        raise ValidationError(
            f"{field_name} is too short ({text_length} characters). "
            f"Minimum required: {min_length} characters. "
            "Please provide more detailed content."
        )
    
    if max_length and text_length > max_length:
        raise ValidationError(
            f"{field_name} is too long ({text_length} characters). "
            f"Maximum allowed: {max_length} characters. "
            "Please shorten the content."
        )
    
    return True


def validate_file_exists(file_path: str) -> bool:
    """
    Validate that a file exists and is readable.
    
    Args:
        file_path: Path to the file to validate
    
    Returns:
        True if file exists and is readable
        
    Raises:
        FileNotFoundError: If file doesn't exist
        PermissionError: If file is not readable
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    if not os.path.isfile(file_path):
        raise ValidationError(f"Path is not a file: {file_path}")
    
    if not os.access(file_path, os.R_OK):
        raise PermissionError(f"File is not readable: {file_path}")
    
    return True


def validate_resume_content(text: str) -> bool:
    """
    Perform basic validation to ensure text looks like a resume.
    
    Args:
        text: Extracted text from resume
    
    Returns:
        True if content appears to be a valid resume
        
    Raises:
        ValidationError: If content doesn't look like a resume
    """
    # Check minimum length
    validate_text_length(text, min_length=100, field_name="Resume")
    
    # Check for common resume indicators (at least one should be present)
    resume_keywords = [
        'experience', 'education', 'skills', 'work', 'projects',
        'university', 'degree', 'job', 'position', 'responsibilities',
        'achievements', 'certifications', 'email', 'phone'
    ]
    
    text_lower = text.lower()
    found_keywords = [kw for kw in resume_keywords if kw in text_lower]
    
    if len(found_keywords) < 2:
        raise ValidationError(
            "Uploaded file doesn't appear to contain resume content. "
            "Please ensure the file contains professional experience, "
            "education, skills, or contact information."
        )
    
    return True
