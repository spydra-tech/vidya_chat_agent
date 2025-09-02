#!/usr/bin/env python3
"""
Debug script to understand CrewAI + LiteLLM integration
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_crewai_direct():
    """Test CrewAI directly to see what's happening"""
    print("🧪 Testing CrewAI directly...")
    
    try:
        from crewai import Agent, Task, Crew, Process, LLM
        
        # Create a simple agent with explicit model
        agent = Agent(
            role="Test Agent",
            goal="Say hello",
            backstory="A test agent",
            verbose=True,
            allow_delegation=False,
            llm=LLM(
                api_key=os.getenv("GEMINI_API_KEY"),
                model="gemini/gemini-1.5-flash",
                temperature=0.7
            )
        )
        
        print("✅ Agent created successfully")
        
        # Create a simple task
        task = Task(
            description="Say 'Hello from CrewAI!'",
            agent=agent,
            expected_output="A greeting"
        )
        
        print("✅ Task created successfully")
        
        # Create crew
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True
        )
        
        print("✅ Crew created successfully")
        
        # Try to execute
        print("🚀 Executing crew...")
        result = crew.kickoff()
        print(f"✅ Result: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"❌ Error type: {type(e).__name__}")
        return False

def test_litellm_direct():
    """Test LiteLLM directly to see what format it expects"""
    print("\n🔌 Testing LiteLLM directly...")
    
    try:
        import litellm
        
        # Set API key
        os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY")
        
        # Test different model formats
        models_to_test = [
            "gemini/gemini-1.5-flash",
            "gemini-1.5-flash",
            "google/gemini-1.5-flash"
        ]
        
        for model in models_to_test:
            try:
                print(f"🧪 Testing model: {model}")
                response = litellm.completion(
                    model=model,
                    messages=[{"role": "user", "content": "Say hello"}],
                    temperature=0.7
                )
                print(f"✅ {model} worked: {response.choices[0].message.content}")
                return True
            except Exception as e:
                print(f"❌ {model} failed: {e}")
        
        return False
        
    except ImportError:
        print("❌ LiteLLM not available")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run debug tests"""
    print("🔍 CrewAI + LiteLLM Debug Test")
    print("=" * 40)
    
    # Test LiteLLM directly first
    if test_litellm_direct():
        print("\n✅ LiteLLM direct test passed")
    else:
        print("\n❌ LiteLLM direct test failed")
    
    # Test CrewAI
    if test_crewai_direct():
        print("\n✅ CrewAI direct test passed")
    else:
        print("\n❌ CrewAI direct test failed")

if __name__ == "__main__":
    main()
