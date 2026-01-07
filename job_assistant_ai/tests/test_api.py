"""
Test FastAPI Endpoints

Validates API functionality:
1. Health check endpoint
2. Job analysis endpoint
3. Application generation endpoint with file upload
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

import asyncio
from fastapi.testclient import TestClient

# Import app
from job_assistant_ai.api.app import app


# Create test client
client = TestClient(app)


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*70)
    print("🏥 TESTING HEALTH CHECK ENDPOINT")
    print("="*70 + "\n")
    
    response = client.get("/health")
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    
    print("\n✅ Health check passed\n")


def test_analyze_job():
    """Test job analysis endpoint"""
    print("\n" + "="*70)
    print("🔍 TESTING JOB ANALYSIS ENDPOINT")
    print("="*70 + "\n")
    
    payload = {
        "job_description": """
        Python Developer Intern at Systems Limited
        Location: Lahore, Pakistan
        
        We are seeking a motivated Python Developer Intern to join our team.
        
        Requirements:
        - Strong foundation in Python programming
        - Experience with Django framework
        - Knowledge of Git version control
        - Data analysis skills with Pandas and NumPy
        - Good communication skills in English
        - Team player with willingness to learn
        
        Responsibilities:
        - Develop and maintain Python applications
        - Collaborate with development team
        - Write clean, maintainable code
        - Participate in code reviews
        
        Stipend: PKR 30,000 - 50,000/month
        """,
        "company_name": "Systems Limited",
        "job_title": "Python Developer Intern",
        "location": "Lahore"
    }
    
    print("Sending request...")
    print(f"Job: {payload['job_title']} at {payload['company_name']}")
    
    response = client.post("/api/v1/analyze-job", json=payload)
    
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success: {data['success']}")
        print(f"Processing Time: {data['processing_time']:.2f}s")
        
        if data.get('required_skills'):
            print(f"\nRequired Skills: {', '.join(data['required_skills'][:5])}")
        
        if data.get('estimated_salary_range'):
            print(f"Salary Range: {data['estimated_salary_range']}")
        
        print("\n✅ Job analysis test passed\n")
    else:
        print(f"\n❌ Test failed: {response.json()}")


def test_generate_application_with_text():
    """Test application generation with resume text"""
    print("\n" + "="*70)
    print("📝 TESTING APPLICATION GENERATION (TEXT)")
    print("="*70 + "\n")
    
    resume_text = """
    Muhammad Faisal Irshad
    Software Engineering Student
    Python Developer
    
    Skills: Python, Django, Pandas, NumPy, Git
    
    Projects:
    - Mind Sense Analyzer (Django + NLP): Built a sentiment analysis web app
    - File Organizer Pro: Python automation tool for file management
    
    Education:
    BS Software Engineering, Superior University, Lahore
    """
    
    payload = {
        "resume_text": resume_text,
        "job_description": "Python Developer Intern at Systems Limited, Lahore. Requirements: Python, Django, Git, Data Analysis.",
        "company_name": "Systems Limited",
        "job_title": "Python Developer Intern",
        "location": "Lahore",
        "skills": "Python, Django"
    }
    
    print("Sending request...")
    print("This will take 20-30 seconds (running all 4 AI agents)...\n")
    
    response = client.post("/api/v1/generate-application", data=payload, timeout=60)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success: {data['success']}")
        print(f"Processing Time: {data['processing_time']:.2f}s")
        
        if data.get('data'):
            package = data['data']
            print(f"\n📊 Application Package:")
            print(f"  - Resume Length: {package['resume_length']} characters")
            print(f"  - Cover Letter: {package['word_count']} words")
            print(f"  - Similar Jobs: {len(package['similar_jobs'])}")
            
            if package['similar_jobs']:
                print(f"\n  First job recommendation:")
                job = package['similar_jobs'][0]
                print(f"    • {job['job_title']} at {job['company_name']}")
                print(f"    • Salary: {job['estimated_salary']}")
        
        print("\n✅ Application generation test passed\n")
    else:
        print(f"\n❌ Test failed: {response.json()}")


def test_generate_application_with_file():
    """Test application generation with resume file upload"""
    print("\n" + "="*70)
    print("📄 TESTING APPLICATION GENERATION (FILE UPLOAD)")
    print("="*70 + "\n")
    
    # Check if test PDF exists
    pdf_path = Path(__file__).parent / "Faisal_Irshad_Python_Developer_Intern.pdf"
    
    if not pdf_path.exists():
        print("⚠️ Test PDF not found, skipping file upload test\n")
        return
    
    print(f"Using resume file: {pdf_path.name}")
    
    with open(pdf_path, 'rb') as f:
        files = {'resume_file': (pdf_path.name, f, 'application/pdf')}
        data = {
            "job_description": """Python Developer Intern at Systems Limited, Lahore
            
Requirements:
- Python programming
- Django framework  
- Git version control
- Data analysis with Pandas and NumPy
- Strong communication skills
- Team collaboration

Responsibilities:
- Develop and maintain Python applications
- Work with Django for web development
- Collaborate with the development team
- Learn and adapt to new technologies

Stipend: PKR 30,000 - 50,000/month""",
            "company_name": "Systems Limited",
            "job_title": "Python Developer Intern",
            "location": "Lahore",
            "skills": "Python, Django, Git"
        }
        
        print("Uploading file and generating application...")
        print("This will take 20-30 seconds...\n")
        
        response = client.post("/api/v1/generate-application", files=files, data=data, timeout=60)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ Success: {data['success']}")
        print(f"Processing Time: {data['processing_time']:.2f}s")
        print("\n✅ File upload test passed\n")
    else:
        print(f"\n❌ Test failed: {response.json()}")


def run_all_tests():
    """Run all API tests"""
    print("\n" + "="*70)
    print("🧪 STARTING API TESTS")
    print("="*70)
    
    try:
        # Test 1: Health check (fast)
        test_health_check()
        
        # Test 2: Job analysis (5-10 seconds)
        test_analyze_job()
        
        # Test 3: Application generation with text (20-30 seconds)
        test_generate_application_with_text()
        
        # Test 4: Application generation with file (20-30 seconds)
        test_generate_application_with_file()
        
        print("\n" + "="*70)
        print("✅ ALL API TESTS COMPLETED SUCCESSFULLY")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()
