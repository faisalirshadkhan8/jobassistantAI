"""Test that environment variables are loaded correctly"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env
env_path = Path(__file__).parent.parent / '.env'
print(f"Loading .env from: {env_path}")
print(f".env exists: {env_path.exists()}")

load_dotenv(dotenv_path=env_path)

# Check environment variables
serper_key = os.getenv("SERPER_API_KEY")
groq_key = os.getenv("GROQ_API_KEY")

print(f"\n✅ SERPER_API_KEY loaded: {bool(serper_key)}")
if serper_key:
    print(f"   Value starts with: {serper_key[:10]}...")

print(f"\n✅ GROQ_API_KEY loaded: {bool(groq_key)}")
if groq_key:
    print(f"   Value starts with: {groq_key[:10]}...")

# Test SerperDevTool initialization
print("\n" + "="*50)
print("Testing SerperDevTool initialization...")
print("="*50)

try:
    from crewai_tools import SerperDevTool
    tool = SerperDevTool()
    print("✅ SerperDevTool initialized successfully!")
except Exception as e:
    print(f"❌ SerperDevTool initialization failed: {e}")
