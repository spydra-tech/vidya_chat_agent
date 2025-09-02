#!/usr/bin/env python3
"""
Test script for Educational Chatroom functionality
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Global imports for all test functions
try:
    from vidya_chat_agent.sme_agents import SubjectMatterExpert, EducationalChatroom, ChatroomManager
    from vidya_chat_agent.web_search import WebSearchEngine, RAGEnhancer
    from vidya_chat_agent.educational_api import router
    IMPORTS_SUCCESSFUL = True
except ImportError as e:
    print(f"❌ Import failed: {e}")
    IMPORTS_SUCCESSFUL = False
    SubjectMatterExpert = None
    EducationalChatroom = None
    ChatroomManager = None
    WebSearchEngine = None
    RAGEnhancer = None
    router = None

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    
    if IMPORTS_SUCCESSFUL:
        print("✅ SME agents imported successfully")
        print("✅ Web search modules imported successfully")
        print("✅ Educational API router imported successfully")
        return True
    else:
        print("❌ Imports failed")
        return False

def test_sme_creation():
    """Test Subject Matter Expert creation"""
    print("\n🤖 Testing SME creation...")
    
    if not IMPORTS_SUCCESSFUL:
        print("❌ Skipping test - imports failed")
        return False
    
    try:
        # Test Python SME
        python_sme = SubjectMatterExpert("python")
        print("✅ Python SME created successfully")
        
        # Test JavaScript SME
        js_sme = SubjectMatterExpert("javascript")
        print("✅ JavaScript SME created successfully")
        
        # Test DSA SME
        dsa_sme = SubjectMatterExpert("dsa")
        print("✅ DSA SME created successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ SME creation failed: {e}")
        return False

def test_chatroom_creation():
    """Test educational chatroom creation"""
    print("\n🏫 Testing chatroom creation...")
    
    if not IMPORTS_SUCCESSFUL:
        print("❌ Skipping test - imports failed")
        return False
    
    try:
        manager = ChatroomManager()
        
        # Create Python chatroom
        python_room_id = manager.create_chatroom("python", enable_rag=True)
        print(f"✅ Python chatroom created: {python_room_id}")
        
        # Create JavaScript chatroom
        js_room_id = manager.create_chatroom("javascript", enable_rag=True)
        print(f"✅ JavaScript chatroom created: {js_room_id}")
        
        # List chatrooms
        chatrooms = manager.list_chatrooms()
        print(f"✅ Chatrooms listed: {len(chatrooms)} found")
        
        return True
        
    except Exception as e:
        print(f"❌ Chatroom creation failed: {e}")
        return False

def test_web_search():
    """Test web search functionality"""
    print("\n🔍 Testing web search...")
    
    if not IMPORTS_SUCCESSFUL:
        print("❌ Skipping test - imports failed")
        return False
    
    try:
        web_search = WebSearchEngine()
        
        # Test DuckDuckGo search
        results = web_search.search("Python programming", "duckduckgo", max_results=3)
        print(f"✅ DuckDuckGo search: {len(results)} results")
        
        # Test Wikipedia search
        wiki_results = web_search.search("JavaScript", "wikipedia", max_results=2)
        print(f"✅ Wikipedia search: {len(wiki_results)} results")
        
        # Test multiple sources
        multi_results = web_search.search_multiple_sources("Python tutorial", max_results=2)
        print(f"✅ Multi-source search: {len(multi_results)} sources")
        
        return True
        
    except Exception as e:
        print(f"❌ Web search failed: {e}")
        return False

def test_rag_enhancement():
    """Test RAG enhancement functionality"""
    print("\n📚 Testing RAG enhancement...")
    
    if not IMPORTS_SUCCESSFUL:
        print("❌ Skipping test - imports failed")
        return False
    
    try:
        rag = RAGEnhancer()
        
        # Test response enhancement
        base_response = "Python is a programming language."
        enhanced = rag.enhance_response("Python programming", "python", base_response)
        print(f"✅ RAG enhancement: {len(enhanced)} characters")
        
        # Test subject resources
        resources = rag.get_subject_resources("python")
        print(f"✅ Subject resources: {len(resources)} found")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG enhancement failed: {e}")
        return False

def test_chat_functionality():
    """Test chat functionality in a chatroom"""
    print("\n💬 Testing chat functionality...")
    
    if not IMPORTS_SUCCESSFUL:
        print("❌ Skipping test - imports failed")
        return False
    
    try:
        manager = ChatroomManager()
        
        # Create a test chatroom
        room_id = manager.create_chatroom("python", enable_rag=True)
        chatroom = manager.get_chatroom(room_id)
        
        # Test chat
        response = chatroom.chat("What is Python?", "student1")
        print(f"✅ Chat response: {len(response)} characters")
        
        # Test lesson plan
        lesson = chatroom.get_lesson_plan("variables", "beginner")
        print(f"✅ Lesson plan: {len(lesson)} characters")
        
        # Test practice exercise
        exercise = chatroom.get_practice_exercise("functions", "beginner")
        print(f"✅ Practice exercise: {len(exercise)} characters")
        
        # Get chat history
        history = chatroom.get_chat_history()
        print(f"✅ Chat history: {len(history)} messages")
        
        return True
        
    except Exception as e:
        print(f"❌ Chat functionality failed: {e}")
        return False

def main():
    """Run all educational tests"""
    print("🚀 Educational Chatroom Test Suite")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_sme_creation,
        test_chatroom_creation,
        test_web_search,
        test_rag_enhancement,
        test_chat_functionality
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All educational tests passed! Your system is ready.")
        print("\n📝 Next steps:")
        print("1. Start the server: python main.py")
        print("2. Visit: http://localhost:8000/docs")
        print("3. Test educational endpoints at: http://localhost:8000/educational")
        print("4. Create chatrooms and start learning!")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
