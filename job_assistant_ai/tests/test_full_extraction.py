"""Test to show FULL PDF extraction including all sections."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from job_assistant_ai.tools.resume_parser import parse_resume_file
from job_assistant_ai.utils.document_processor import get_text_stats

pdf_path = "tests/Faisal_Irshad_Python_Developer_Intern.pdf"

print("="*70)
print("COMPLETE PDF EXTRACTION - ALL SECTIONS")
print("="*70)

text = parse_resume_file(pdf_path)
stats = get_text_stats(text)

print(f"\nTotal characters: {stats['char_count']}")
print(f"Total words: {stats['word_count']}")
print(f"Total lines: {stats['line_count']}")

print("\n" + "="*70)
print("FULL EXTRACTED TEXT (Every Single Character):")
print("="*70)
print(text)
print("\n" + "="*70)
print("END OF EXTRACTION")
print("="*70)

# Check for key sections
sections = ['Objective', 'Technical Skills', 'Projects', 'Education', 'Experience']
print("\n✓ Section Check:")
for section in sections:
    if section.lower() in text.lower():
        print(f"  ✓ {section}: FOUND")
    else:
        print(f"  ✗ {section}: MISSING")
