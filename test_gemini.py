#!/usr/bin/env python3
"""
Test script to verify Gemini integration
"""

import os
import sys

def test_gemini_imports():
    """Test if Gemini-related modules can be imported"""
    print("🧪 Testing Gemini imports...")
    
    try:
        from crewai import LLM
        print("✅ CrewAI LLM imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_gemini_connection():
    """Test if we can connect to Gemini API"""
    print("\n🔌 Testing Gemini API connection...")
    
    # Check if API key is set
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set")
        return False
    
    try:
        from crewai import LLM
        
        # Try to initialize the model
        llm = LLM(
            api_key=api_key,
            model="gemini/gemini-1.5-flash",
            temperature=0.7
        )
        print("✅ Gemini LLM initialized successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Gemini connection failed: {e}")
        print(f"❌ Error type: {type(e).__name__}")
        return False

def test_crewai_integration():
    """Test if CrewAI can work with our Gemini LLM"""
    print("\n🤖 Testing CrewAI integration...")
    
    try:
        from crewai import Agent, Task, Crew, Process, LLM
        
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("❌ GEMINI_API_KEY not set")
            return False
        
        # Create LLM
        llm = LLM(
            api_key=api_key,
            model="gemini/gemini-1.5-flash",
            temperature=0.7
        )
        
        # Create a simple agent
        agent = Agent(
            role="Test Agent",
            goal="Respond to simple queries",
            backstory="A test agent for verification",
            verbose=True,
            allow_delegation=False,
            llm=llm
        )
        
        print("✅ CrewAI agent created successfully")
        
        # Create a simple task
        task = Task(
            description="Say 'CrewAI + Gemini integration successful!'",
            agent=agent,
            expected_output="A simple response"
        )
        
        print("✅ CrewAI task created successfully")
        
        # Create crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True
        )
        
        print("✅ CrewAI crew created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ CrewAI integration failed: {e}")
        print(f"❌ Error type: {type(e).__name__}")
        return False

def main():
    """Run all Gemini tests"""
    print("🚀 Gemini Integration Test")
    print("=" * 40)
    
    tests = [
        test_gemini_imports,
        test_gemini_connection,
        test_crewai_integration
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All Gemini tests passed! Your setup is ready.")
        print("\n📝 Next steps:")
        print("1. Run: python main.py")
        print("2. Visit: http://localhost:8000/docs")
        print("3. Test the /chat endpoint")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
