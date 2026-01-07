"""
Real-world test of Job Assistant AI Crew.
Uses actual PDF resume and real job description.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from job_assistant_ai.crew import JobAssistantAi
from job_assistant_ai.tools.resume_parser import parse_resume_file

# Real job description for Python Developer Intern
JOB_DESCRIPTION = """
Python Developer Intern
Systems Limited - Lahore, Pakistan

We are seeking a motivated Python Developer Intern to join our development team. This is an excellent opportunity for fresh graduates to gain hands-on experience in real-world software development.

Requirements:
- Currently pursuing or recently completed BS in Software Engineering/Computer Science
- Strong foundation in Python programming
- Understanding of web frameworks (Django/Flask preferred)
- Knowledge of data analysis libraries (Pandas, NumPy)
- Familiarity with Git and version control
- Good problem-solving and analytical skills
- Excellent communication skills in English
- Team player with eagerness to learn

Responsibilities:
- Develop and maintain Python applications
- Work with Django framework for web development
- Assist in data analysis and automation tasks
- Write clean, maintainable code
- Collaborate with senior developers
- Participate in code reviews
- Learn and implement best practices

What We Offer:
- Stipend: PKR 30,000 - 50,000/month
- Mentorship from experienced developers
- Learning and growth opportunities
- Modern work environment
- Potential for full-time conversion
- Hybrid work model

Location: Lahore, Pakistan
Job Type: Internship (3-6 months)
"""

print("=" * 70)
print("JOB ASSISTANT AI - REAL DATA TEST")
print("=" * 70)

# Use the actual PDF resume
resume_path = "tests/Faisal_Irshad_Python_Developer_Intern.pdf"

print(f"\n📄 Parsing resume: {resume_path}")

try:
    resume_text = parse_resume_file(resume_path)
    print(f"✓ Resume parsed: {len(resume_text)} characters")
    print(f"  Candidate: Muhammad Faisal Irshad")
except Exception as e:
    print(f"✗ Failed to parse resume: {e}")
    sys.exit(1)

# Prepare inputs
inputs = {
    'resume_text': resume_text,
    'job_description': JOB_DESCRIPTION,
    'company_name': 'Systems Limited',
    'job_title': 'Python Developer Intern',
    'location': 'Lahore',
    'skills': 'Python, Django, Pandas, NumPy, Git'
}

print("\n🎯 Target Position:")
print(f"   Company: {inputs['company_name']}")
print(f"   Role: {inputs['job_title']}")
print(f"   Location: {inputs['location']}")

print("\n" + "=" * 70)
print("🚀 Starting AI Crew Workflow...")
print("   This will take 30-60 seconds with 4 AI agents working sequentially")
print("=" * 70)
print("\nAgent Workflow:")
print("  1. Job Analyzer → Analyzing requirements & salary")
print("  2. Resume Optimizer → Tailoring resume for ATS")
print("  3. Cover Letter Writer → Writing 250-350 word letter")
print("  4. Job Finder → Searching similar opportunities (Serper API)")
print("\n" + "-" * 70)

try:
    crew = JobAssistantAi()
    result = crew.kickoff_with_validation(inputs=inputs)
    
    print("\n" + "=" * 70)
    
    if result['success']:
        print("✓ SUCCESS! Complete job application package generated")
        print("=" * 70)
        print(f"⏱️  Processing time: {result['processing_time']:.2f} seconds")
        print(f"📊 Data: {type(result['data'])}")
        
        print("\n✓ Generated:")
        print("  1. ✓ Job Analysis (requirements, PKR salary estimate)")
        print("  2. ✓ Optimized Resume (ATS-friendly)")
        print("  3. ✓ Cover Letter (250-350 words)")
        print("  4. ✓ Similar Job Recommendations (5-7 positions)")
        
        print("\nℹ️  Results are displayed in the crew output above.")
        print("   Scroll up to see detailed output from each agent.")
        
    else:
        print("✗ FAILED")
        print("=" * 70)
        print(f"Error: {result['error']}")
        print(f"Processing time: {result['processing_time']:.2f} seconds")
        sys.exit(1)

except KeyboardInterrupt:
    print("\n\n⚠️  Test interrupted by user")
    sys.exit(1)
    
except Exception as e:
    print(f"\n\n✗ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 70)
print("Test completed successfully!")
print("=" * 70)
