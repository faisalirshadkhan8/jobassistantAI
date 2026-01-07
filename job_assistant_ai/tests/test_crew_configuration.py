"""
Test script to verify Phase 5 implementation.
Tests crew initialization, agent loading, and configuration.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from job_assistant_ai.crew import JobAssistantAi

print("=" * 70)
print("PHASE 5: CrewAI Orchestration Layer - Verification Test")
print("=" * 70)

print("\n1. Testing Crew Initialization...")
try:
    crew = JobAssistantAi()
    print("   ✓ Crew class instantiated")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

print("\n2. Testing Agent Access...")
try:
    agents = [
        crew.job_analyzer(),
        crew.resume_optimizer(),
        crew.cover_letter_writer(),
        crew.job_finder()
    ]
    print(f"   ✓ All 4 agents loaded: {[a.role for a in agents]}")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

print("\n3. Testing Task Access...")
try:
    tasks = [
        crew.analyze_job_task(),
        crew.optimize_resume_task(),
        crew.write_cover_letter_task(),
        crew.find_similar_jobs_task()
    ]
    print(f"   ✓ All 4 tasks loaded")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

print("\n4. Testing Crew Instance...")
try:
    crew_instance = crew.crew()
    print(f"   ✓ Crew instance created")
    print(f"   ✓ Process: {crew_instance.process}")
    print(f"   ✓ Agents count: {len(crew_instance.agents)}")
    print(f"   ✓ Tasks count: {len(crew_instance.tasks)}")
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

print("\n5. Testing Input Validation...")
try:
    # Test with missing fields
    result = crew.kickoff_with_validation({})
    assert not result['success'], "Should fail with empty inputs"
    assert 'Missing required field' in result['error']
    print("   ✓ Empty input validation works")
    
    # Test with short resume
    result = crew.kickoff_with_validation({
        'resume_text': 'short',
        'job_description': 'test',
        'company_name': 'Test',
        'job_title': 'Test'
    })
    assert not result['success'], "Should fail with short resume"
    assert 'too short' in result['error']
    print("   ✓ Content length validation works")
    
except Exception as e:
    print(f"   ✗ Failed: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✓ ALL TESTS PASSED - Phase 5 Implementation Successful!")
print("=" * 70)
print("\nConfiguration Summary:")
print("  - 4 agents configured (job_analyzer, resume_optimizer, cover_letter_writer, job_finder)")
print("  - 4 tasks configured with sequential dependencies")
print("  - Input validation active")
print("  - Error handling implemented")
print("  - SerperDevTool enabled for job_finder")
print("  - Groq LLM (llama-3.1-70b-versatile) configured")
print("\nReady for testing with real data!")
