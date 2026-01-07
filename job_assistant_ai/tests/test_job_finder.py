"""
Test job_finder agent in isolation
"""
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables first
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from job_assistant_ai.crew import JobAssistantAi


def test_job_finder():
    """Test job_finder agent with mock context"""
    
    print("\n" + "="*70)
    print("🔍 TESTING JOB FINDER AGENT")
    print("="*70 + "\n")
    
    # Minimal inputs to test job finder
    inputs = {
        'resume_text': """Muhammad Faisal Irshad
Software Engineering Student
Python Developer
Skills: Python, Django, Pandas, NumPy, Git
Projects: Mind Sense Analyzer (Django + NLP), File Organizer Pro
Education: BS Software Engineering, Superior University, Lahore""",
        'job_description': """Python Developer Intern at Systems Limited
Location: Lahore, Pakistan
Requirements: Python, Django, Git, Data Analysis
Stipend: PKR 30,000 - 50,000/month""",
        'company_name': 'Systems Limited',
        'job_title': 'Python Developer Intern',
        'location': 'Lahore',
        'skills': 'Python, Django'
    }
    
    try:
        print("Initializing crew...")
        crew = JobAssistantAi()
        
        print("Starting job finder workflow...")
        print("Note: This will execute all 4 agents in sequence")
        print("(Job Analyzer → Resume Optimizer → Cover Letter → Job Finder)\n")
        
        result = crew.kickoff_with_validation(inputs=inputs)
        
        print("\n" + "="*70)
        print("✅ JOB FINDER TEST SUCCESSFUL")
        print("="*70)
        print("\nFull Result:")
        print(result)
        
        return result
        
    except Exception as e:
        print("\n" + "="*70)
        print("❌ JOB FINDER TEST FAILED")
        print("="*70)
        print(f"\nError: {str(e)}")
        
        if "rate_limit" in str(e).lower():
            print("\n💡 Rate limit hit. Wait 15-20 seconds and try again.")
        
        raise


if __name__ == "__main__":
    test_job_finder()
