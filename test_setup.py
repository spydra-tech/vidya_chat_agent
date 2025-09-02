#!/usr/bin/env python3
"""
Test script to verify the Vidya Chat Agent setup
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        # Add src to path
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
        
        # Test basic imports
        from vidya_chat_agent import __version__
        print(f"✅ vidya_chat_agent imported successfully (v{__version__})")
        
        from vidya_chat_agent.config import config
        print("✅ Configuration module imported successfully")
        
        from vidya_chat_agent.agents import VidyaChatAgents
        print("✅ Agents module imported successfully")
        
        from vidya_chat_agent.api import app
        print("✅ API module imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\n🔧 Testing configuration...")
    
    try:
        from vidya_chat_agent.config import config
        
        # Test config attributes
        assert hasattr(config, 'GEMINI_API_KEY'), "Config missing GEMINI_API_KEY"
        assert hasattr(config, 'GEMINI_MODEL'), "Config missing GEMINI_MODEL"
        assert hasattr(config, 'HOST'), "Config missing HOST"
        assert hasattr(config, 'PORT'), "Config missing PORT"
        
        print("✅ Configuration structure is correct")
        
        # Test config validation (will fail without API key, but that's expected)
        print("⚠️  Note: Configuration validation will fail without GEMINI_API_KEY set")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_fastapi_app():
    """Test FastAPI app creation"""
    print("\n🚀 Testing FastAPI app...")
    
    try:
        from vidya_chat_agent.api import app
        
        # Check if app is a FastAPI instance
        from fastapi import FastAPI
        assert isinstance(app, FastAPI), "App is not a FastAPI instance"
        
        # Check if routes are registered
        routes = [route.path for route in app.routes]
        expected_routes = ['/', '/health', '/chat', '/agents/info', '/agents/reset']
        
        for route in expected_routes:
            assert route in routes, f"Route {route} not found"
        
        print("✅ FastAPI app created successfully")
        print(f"✅ Routes registered: {routes}")
        
        return True
        
    except Exception as e:
        print(f"❌ FastAPI test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Vidya Chat Agent Setup Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_configuration,
        test_fastapi_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your setup is ready.")
        print("\n📝 Next steps:")
        print("1. Set your GEMINI_API_KEY environment variable")
        print("2. Run: python main.py")
        print("3. Visit: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
