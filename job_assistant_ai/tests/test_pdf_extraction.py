"""Quick test script for PDF extraction."""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from job_assistant_ai.tools.resume_parser import parse_resume_file
from job_assistant_ai.utils.document_processor import get_text_stats

pdf_path = "tests/Faisal_Irshad_Python_Developer_Intern.pdf"

print("="*60)
print("Testing PDF Extraction")
print("="*60)
print(f"File: {pdf_path}\n")

try:
    text = parse_resume_file(pdf_path)
    stats = get_text_stats(text)
    
    print("✓ PDF extraction SUCCESSFUL!\n")
    print("Statistics:")
    print(f"  Characters: {stats['char_count']}")
    print(f"  Words: {stats['word_count']}")
    print(f"  Lines: {stats['line_count']}")
    print("\n" + "="*60)
    print("First 600 characters:")
    print("="*60)
    print(text[:600])
    print("\n" + "="*60)
    print("Last 400 characters:")
    print("="*60)
    print(text[-400:])
    
except Exception as e:
    print(f"✗ FAILED: {e}")
